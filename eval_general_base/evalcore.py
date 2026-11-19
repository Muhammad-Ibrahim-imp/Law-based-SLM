"""Shared model loading and scoring for the general-base evaluation.

Runs inside the Modal image (needs torch/transformers). Every entry point takes
the checkpoint path and config path, so the same code evaluates the legal and
SFT models by changing arguments.

Document-start format (decided in Step 0, see LOG.md): training documents are
`encode(text) + [EOS]` packed back to back, no BOS, so a document normally
starts right after EOS (id 0). We therefore prepend EOS (and nothing else) to
every document / prompt / benchmark context, for our model and for SmolLM2.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

EOS_ID = 0  # SmolLM2 "<|endoftext|>"; the id the shards use as document separator
OURS = "ours"


class OurLM:
    """Our model (repo class + config), fp32 weights; forward under bf16 autocast like training."""

    kind = OURS

    def __init__(self, config_path: str, checkpoint_path: str, device: torch.device,
                 weight_dtype: torch.dtype = torch.float32):
        from experiments.config import load_experiment_config
        from experiments.models import build_experiment_model
        from generation.load import _load_weights  # handles model_state_dict / _orig_mod / sidecar

        cfg = load_experiment_config(config_path)
        model = build_experiment_model(cfg)
        model.load_state_dict(_load_weights(Path(checkpoint_path)))
        self.model = model.to(device=device, dtype=weight_dtype).eval()
        self.device = device
        self.max_len = model.config.max_seq_len
        self.name = Path(checkpoint_path).stem

    def logits(self, ids: torch.Tensor, attn: torch.Tensor | None = None) -> torch.Tensor:
        # Right padding only: causal attention keeps real positions unaffected by pads.
        return self.model(ids)


class HFLM:
    """A Hugging Face causal LM with the same interface (fp32 weights, bf16 autocast)."""

    kind = "hf"

    def __init__(self, name: str, device: torch.device, revision: str | None = None,
                 weight_dtype: torch.dtype = torch.float32):
        from transformers import AutoModelForCausalLM

        self.model = AutoModelForCausalLM.from_pretrained(
            name, revision=revision, dtype=weight_dtype).to(device).eval()
        self.device = device
        self.max_len = int(getattr(self.model.config, "max_position_embeddings", 2048))
        self.name = name.split("/")[-1] + (f"@{revision}" if revision else "")

    def logits(self, ids: torch.Tensor, attn: torch.Tensor | None = None) -> torch.Tensor:
        return self.model(input_ids=ids, attention_mask=attn).logits


def load_model(spec: str, device: torch.device, config_path: str | None = None,
               weight_dtype: torch.dtype = torch.float32):
    """spec = 'ours:<checkpoint>' or an HF id, optionally '@revision'."""
    if spec.startswith("ours:"):
        return OurLM(config_path, spec[5:], device, weight_dtype)
    name, _, rev = spec.partition("@")
    return HFLM(name, device, rev or None, weight_dtype)


@torch.no_grad()
def forward_logits(lm, ids: torch.Tensor, attn: torch.Tensor | None, autocast: bool = True):
    with torch.autocast(device_type=lm.device.type, dtype=torch.bfloat16, enabled=autocast):
        return lm.logits(ids, attn)


def split_documents(shard: np.ndarray) -> list[np.ndarray]:
    """Documents of an EOS-separated shard (EOS removed)."""
    ends = np.flatnonzero(shard == EOS_ID)
    starts = np.concatenate([[0], ends[:-1] + 1])
    return [shard[s:e] for s, e in zip(starts, ends)]


@torch.no_grad()
def score_documents(lm, docs: list[np.ndarray], max_tokens: int, token_budget: int = 16384,
                    log_every: int = 2000) -> tuple[np.ndarray, np.ndarray]:
    """Per-token NLL of each document scored from its own start.

    Sequence = [EOS] + doc + [EOS], truncated to max_tokens + 1, so up to
    max_tokens targets (the doc's tokens and its closing EOS).
    Returns (offsets[n_docs+1], nll float32[total_targets]) in input order.
    """
    seqs = [np.concatenate([[EOS_ID], d, [EOS_ID]])[: max_tokens + 1].astype(np.int64) for d in docs]
    n_targets = np.array([len(s) - 1 for s in seqs])
    offsets = np.concatenate([[0], np.cumsum(n_targets)])
    out = np.zeros(offsets[-1], dtype=np.float32)
    order = np.argsort(-n_targets, kind="stable")
    i = done = 0
    while i < len(order):
        length = n_targets[order[i]]
        bsz = max(1, token_budget // length)
        idx = order[i: i + bsz]
        ids = torch.zeros((len(idx), length + 1), dtype=torch.long)
        attn = torch.zeros((len(idx), length), dtype=torch.long)
        for row, j in enumerate(idx):
            s = torch.from_numpy(seqs[j])
            ids[row, : len(s)] = s
            attn[row, : len(s) - 1] = 1
        ids = ids.to(lm.device)
        attn = attn.to(lm.device)
        logits = forward_logits(lm, ids[:, :-1], attn)
        nll = F.cross_entropy(logits.float().transpose(1, 2), ids[:, 1:], reduction="none")
        nll = nll.cpu().numpy()
        for row, j in enumerate(idx):
            out[offsets[j]: offsets[j + 1]] = nll[row, : n_targets[j]]
        i += len(idx)
        done += len(idx)
        if done // log_every != (done - len(idx)) // log_every:
            print(f"  scored {done}/{len(order)} docs", flush=True)
    return offsets, out


def mean_ci(per_doc_sum: np.ndarray, per_doc_n: np.ndarray, reps: int = 2000, seed: int = 0):
    """Token-weighted mean NLL with a bootstrap over documents (ratio estimator)."""
    rng = np.random.default_rng(seed)
    k = len(per_doc_sum)
    idx = rng.integers(0, k, size=(reps, k))
    boots = per_doc_sum[idx].sum(1) / per_doc_n[idx].sum(1)
    return float(per_doc_sum.sum() / per_doc_n.sum()), float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))


assert math.isclose(mean_ci(np.array([2.0, 4.0]), np.array([1, 1]), reps=10)[0], 3.0)
