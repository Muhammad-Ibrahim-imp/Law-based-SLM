"""Checkpointable variant of the pinned Laya train_model loop (frozen encoder)."""

import math
import random
import time
from dataclasses import asdict

import numpy as np
import torch
from laya.common import collate_items
from laya.train import _forward, draw_option_order, encode_item, optimizer_updates, rlcd_loss, sigma_at


def atomic_save(state, path):
    temporary = path.with_suffix(".tmp")
    with temporary.open("wb") as handle:
        torch.save(state, handle)
        handle.flush()
        import os
        os.fsync(handle.fileno())
    temporary.replace(path)


def train(model, tok, items, cfg, device, lengths, path, identity, *, resume=False,
          stop_step=None, checkpoint_every=250, on_epoch_end=None, on_save=None, deadline=None,
          resume_path=None, on_ready=None, on_step=None):
    cfg.validate()
    if not (cfg.freeze_encoder and cfg.loss == "rlcd" and items):
        raise ValueError("This runner requires frozen-encoder RLCD and nonempty data")
    amp = (device.type == "cuda") if cfg.amp is None else bool(cfg.amp)
    model.encoder.requires_grad_(False)
    model.head_checkpointing = amp if cfg.gradient_checkpointing is None else bool(cfg.gradient_checkpointing)
    model.to(device).train()
    model.encoder.eval()
    params = [p for n, p in model.named_parameters() if not n.startswith("encoder.") and p.requires_grad]
    optimizer = torch.optim.AdamW([{"params": params, "lr": cfg.head_lr}], weight_decay=cfg.weight_decay)
    n_batches = math.ceil(len(items) / cfg.micro_batch)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=optimizer_updates(len(items), cfg.micro_batch, cfg.grad_accum, cfg.epochs),
        eta_min=cfg.min_lr,
    )
    scaler = torch.amp.GradScaler("cuda") if amp and device.type == "cuda" else None
    torch.manual_seed(cfg.seed)
    order_rng = random.Random(cfg.seed)
    spec = {"config": asdict(cfg), "identity": identity, "items": len(items), "lengths": lengths}
    epoch = cursor = step = 0
    total = 0.0
    history = []
    if resume:
        # This checkpoint is created and consumed by the same trusted run.
        state = torch.load(resume_path or path, map_location="cpu", weights_only=False)
        if state["spec"] != spec or state["accumulation"] != 0:
            raise ValueError("Resume configuration or accumulation position differs")
        model.load_state_dict(state["model"], strict=True)
        optimizer.load_state_dict(state["optimizer"])
        scheduler.load_state_dict(state["scheduler"])
        if scaler is not None:
            scaler.load_state_dict(state["scaler"])
        epoch, cursor, step, total, history = state["position"]
        random.setstate(state["python"])
        np.random.set_state(state["numpy"])
        torch.set_rng_state(state["cpu"])
        if device.type == "cuda":
            torch.cuda.set_rng_state_all(state["cuda"])
        order_rng.setstate(state["options"])
        del state
        print(f"Resuming at epoch {epoch + 1}, micro-batch {cursor}, optimizer step {step}", flush=True)
    if on_ready is not None:
        on_ready(model)

    def save():
        atomic_save({
            "spec": spec, "model": model.state_dict(), "optimizer": optimizer.state_dict(),
            "scheduler": scheduler.state_dict(), "scaler": scaler.state_dict() if scaler else None,
            "position": (epoch, cursor, step, total, history), "accumulation": 0,
            "python": random.getstate(), "numpy": np.random.get_state(), "cpu": torch.get_rng_state(),
            "cuda": torch.cuda.get_rng_state_all() if device.type == "cuda" else [],
            "options": order_rng.getstate(),
        }, path)
        if on_save is not None:
            on_save()

    while epoch < cfg.epochs:
        # Shuffling row indices uses the same swaps as shuffling a materialized copy.
        epoch_order = list(range(len(items)))
        random.Random(cfg.seed + epoch).shuffle(epoch_order)
        sigma = sigma_at(epoch, cfg.epochs, cfg.sigma_start, cfg.sigma_end)
        optimizer.zero_grad(set_to_none=True)
        for index in range(cursor, n_batches):
            start = index * cfg.micro_batch
            chunk = [items[row] for row in epoch_order[start:start + cfg.micro_batch]]
            encoded = [encode_item(tok, item, *lengths, draw_option_order(item, order_rng, cfg.shuffle_options), False)
                       for item in chunk]
            batch = collate_items([encoded], tok.pad_token_id)
            logits = _forward(model, batch, device, amp, cfg.freeze_encoder)
            loss = rlcd_loss(logits, batch["target"].to(device), batch["marker_mask"].to(device),
                             batch["qtype"].to(device), sigma, cfg.rl_samples, cfg.w_sph, cfg.w_rps)
            window_start = (index // cfg.grad_accum) * cfg.grad_accum
            scaled = loss / min(cfg.grad_accum, n_batches - window_start)
            if scaler is None:
                scaled.backward()
            else:
                scaler.scale(scaled).backward()
            total += loss.item()
            cursor = index + 1
            if cursor % cfg.grad_accum == 0 or cursor == n_batches:
                if scaler is not None:
                    scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(params, cfg.grad_clip)
                if scaler is None:
                    optimizer.step()
                else:
                    scaler.step(optimizer)
                    scaler.update()
                scheduler.step()
                optimizer.zero_grad(set_to_none=True)
                step += 1
                if on_step is not None:
                    on_step(step, loss.item())
                stop = step == stop_step or (deadline is not None and time.monotonic() >= deadline)
                if stop or (checkpoint_every and step % checkpoint_every == 0):
                    save()
                if stop:
                    return history, step
                if cfg.log_every and step % cfg.log_every == 0:
                    print(f"train epoch {epoch + 1} step {step}: loss {loss.item():.6f}", flush=True)
        if on_epoch_end is not None and deadline is not None and time.monotonic() >= deadline:
            save()
            return history, step
        if on_save is not None:
            save()
        history.append(total / n_batches)
        if on_epoch_end is not None:
            on_epoch_end(epoch, history[-1])
        epoch += 1
        cursor = 0
        total = 0.0
    if on_save is not None:
        save()
    model.eval()
    return history, step
