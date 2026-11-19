"""Is the old 1B-run validation split (5,026,238 tokens, sha256 dc0e60...) a prefix of the 5B split?
If so, both splits came from the same document stream and split rule, so the 1B train set is
(approximately) the first ~1B tokens of the 5B train stream."""
import hashlib
from pathlib import Path

import numpy as np

OLD_TOKENS = 5_026_238
OLD_SHA = "dc0e6057646ea9197fd6a3917916eab5effa31f3ff529da2608311906b6831cb"
arr = np.fromfile(Path(__file__).resolve().parents[1] / "data/gemma3-step9490-validation-shard_00000.bin",
                  dtype=np.uint16)
prefix = arr[:OLD_TOKENS]
print("prefix sha256 matches old split:", hashlib.sha256(prefix.tobytes()).hexdigest() == OLD_SHA)
print("prefix ends with EOS:", int(prefix[-1]) == 0, "docs in prefix:", int((prefix == 0).sum()))
