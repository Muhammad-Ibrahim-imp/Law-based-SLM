"""Write logs/expected_volume_sha256.json: SHA-256 of local copies, keyed by path on the eval volume.
Extra pairs can be given as  local=remote  arguments."""
import hashlib
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
PAIRS = {
    "checkpoints/gemma3_200m_step9490.pt": BASE / "checkpoints/gemma3_200m_step9490.pt",
    "dataset_5b/manifest.json": BASE / "data/gemma3-step9490-manifest.json",
    "dataset_5b/general_validation/shard_00000.bin": BASE / "data/gemma3-step9490-validation-shard_00000.bin",
    "configs/gemma3_200m.json": BASE.parent / "configs/training/200m/gemma3_200m.json",
}
for arg in sys.argv[1:]:
    local, remote = arg.split("=")
    PAIRS[remote] = Path(local)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


out = {remote: sha256(local) for remote, local in PAIRS.items()}
(BASE / "logs/expected_volume_sha256.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
