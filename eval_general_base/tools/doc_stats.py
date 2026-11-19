"""Document-length stats of the validation shard (documents end with EOS id 0)."""
import sys
from pathlib import Path

import numpy as np

shard = Path(sys.argv[1] if len(sys.argv) > 1 else
             Path(__file__).resolve().parents[1] / "data/gemma3-step9490-validation-shard_00000.bin")
arr = np.fromfile(shard, dtype=np.uint16)
ends = np.flatnonzero(arr == 0)
lengths = np.diff(np.concatenate([[-1], ends])) - 1  # tokens excluding the EOS
print("docs", lengths.size, "mean", lengths.mean().round(1), "median", np.median(lengths))
for t in (128, 512, 1024, 2048, 4096, 6144, 8192):
    print(f">= {t}: {(lengths >= t).sum()} docs")
print("max", lengths.max())
