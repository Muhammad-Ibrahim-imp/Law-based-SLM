"""Verify local copies (SHA-256 vs manifest / preserved checksums) and inspect the shard.

Usage: python eval_general_base/tools/verify_local.py [--checkpoint PATH]
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


ap = argparse.ArgumentParser()
ap.add_argument("--checkpoint", default=str(BASE / "checkpoints/gemma3_200m_step9490.pt"))
args = ap.parse_args()

manifest = json.loads((BASE / "data/gemma3-step9490-manifest.json").read_text())
entry = manifest["categories"]["general_validation"]["shards"][0]
shard = BASE / "data/gemma3-step9490-validation-shard_00000.bin"
digest = sha256(shard)
print("shard sha256", digest, "OK" if digest == entry["checksum_sha256"] else "MISMATCH")
arr = np.fromfile(shard, dtype=np.uint16)
print("shard tokens", arr.size, "manifest", entry["tokens"], "bytes", shard.stat().st_size)
print("windows of 8193:", arr.size // 8193, "scored tokens", (arr.size // 8193) * 8192)
counts = Counter({i: int((arr == i).sum()) for i in range(5)})
print("special-id counts (0..4):", dict(counts), "last token", int(arr[-1]))

preserved = json.loads((BASE / "logs/preserved_sha256.json").read_text())
for name, path in [("summary.json", BASE / "logs/summary.json"),
                   ("metrics.jsonl", BASE / "logs/metrics.jsonl"),
                   ("checkpoint.pt", Path(args.checkpoint))]:
    if path.exists():
        d = sha256(path)
        print(name, d, "OK" if d == preserved[name] else "MISMATCH vs preserved")
    else:
        print(name, "missing locally")

vals = [json.loads(l) for l in (BASE / "logs/metrics.jsonl").read_text().splitlines()
        if '"validation"' in l]
by_tokens = Counter(v["validation_tokens"] for v in vals)
print("validation events:", len(vals), "by validation_tokens:", dict(by_tokens))
for v in vals:
    print("  step", v["optimizer_step"], "loss", round(v["validation_loss"], 4), "tokens", v["validation_tokens"])
