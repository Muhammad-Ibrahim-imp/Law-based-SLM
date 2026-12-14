"""Benchmark the stock and frozen-feature Laya paths on an A100."""

import itertools
import time

import torch
from laya.common import collate_items
from torch.nn import functional as F

from evaluate_laya import LABELS, encode_rows, split_rows


class LegalHead(torch.nn.Module):
    """Classify the four legal routes from Laya's frozen choice-marker features."""

    def __init__(self, model):
        super().__init__()
        self.projection = torch.nn.Linear(4 * model.encoder.config.hidden_size, len(LABELS))

    def forward(self, features):
        return self.projection(features.flatten(1).float())


def batches(agent, root, split, size):
    while True:
        items = encode_rows(agent, split_rows(root, split, shard_limit=1))
        while len(window := list(itertools.islice(items, 512))) == 512:
            window.sort(key=lambda item: len(item[0]["ids"]))
            for offset in range(0, len(window), size):
                yield collate_items(window[offset:offset + size], agent.tok.pad_token_id)


def extract_features(agent, batch):
    features = []
    handle = agent.model.scorer.register_forward_pre_hook(lambda _module, args: features.append(args[0]))
    try:
        with torch.no_grad():
            agent._infer(batch)
    finally:
        handle.remove()
    if len(features) != 1:
        raise RuntimeError("Expected one native scorer call per legal-routing batch")
    return features[0]


def measure(agent, root, mode, batch_size, deadline, log):
    train = mode == "train"
    seen = steps = 0
    split = "train" if train else "test"
    head = optimizer = None
    if train:
        torch.manual_seed(42)
        head = LegalHead(agent.model).to(agent.device)
        optimizer = torch.optim.AdamW(head.parameters(), lr=1e-4)
    pending = 0
    elapsed = 0.0
    torch.cuda.reset_peak_memory_stats()
    for batch in batches(agent, root, split, batch_size):
        if not seen:
            started = time.perf_counter()
        if train:
            features = extract_features(agent, batch)
            targets = batch["label"].to(agent.device)
            loss = F.cross_entropy(head(features), targets, reduction="sum")
            (loss / 256).backward()
            pending += len(targets)
            if pending == 256:
                steps += 1
                optimizer.param_groups[0]["lr"] = 1e-4 * min(1.0, steps / 254)
                optimizer.step()
                optimizer.zero_grad(set_to_none=True)
                pending = 0
                if steps % 10 == 0:
                    log("pilot_train_microbatch_loss", loss.item() / len(targets), step=steps)
        else:
            with torch.inference_mode():
                agent._infer(batch)
        if agent.cpu_fallback_count:
            agent.cpu_fallback_count = 0
            raise torch.OutOfMemoryError("Laya retried a GPU batch on CPU")
        seen += batch["label"].numel()
        if seen % 512 == 0:
            torch.cuda.synchronize()
            elapsed = time.perf_counter() - started
            if time.perf_counter() >= deadline:
                break
    if not seen:
        raise RuntimeError(f"No {mode} batches processed")
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - started
    return {
        "rows": seen,
        "seconds": elapsed,
        "rows_per_second": seen / elapsed,
        "optimizer_steps": steps,
        "peak_vram_bytes": torch.cuda.max_memory_reserved(),
    }
