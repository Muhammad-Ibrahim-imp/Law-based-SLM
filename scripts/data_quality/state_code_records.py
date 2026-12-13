"""Which state and edition is each Pile of Law state_code record? Read-only.

Raw records carry only ``created_timestamp`` (edition year) and a shared Google Drive
URL, so the state is inferred from the text: the most frequent state name, with the
counts of the top three kept for checking by eye. Writes
results/data_quality/_parts/state_code_records.json (one entry per split:record).

    python -m scripts.data_quality.state_code_records
"""
from __future__ import annotations

import json
import lzma
import re
from collections import Counter
from pathlib import Path

from data.quality import STATES

RAW = Path.home() / ".cache/huggingface/hub/datasets--pile-of-law--pile-of-law/snapshots/" \
                    "2e96169e7e4b43f8ea36230515ebb44b27423b94/data"
OUT = Path("results/data_quality/_parts/state_code_records.json")
NAME = re.compile(r"\b(" + "|".join(sorted(STATES, key=len, reverse=True)) + r")\b")


def main() -> None:
    out = {}
    for split in ("train", "validation"):
        with lzma.open(RAW / f"{split}.state_code.jsonl.xz", "rt", encoding="utf-8") as fh:
            for ri, line in enumerate(fh):
                r = json.loads(line)
                text = r.get("text") or ""
                c = Counter(NAME.findall(text))
                # "Virginia" inside "West Virginia" is excluded by the longest-first alternation
                top = c.most_common(3)
                out[f"{split}:{ri}"] = {"edition": r.get("created_timestamp"), "chars": len(text),
                                        "state": top[0][0] if top else None, "top3": top,
                                        "share": round(top[0][1] / max(sum(c.values()), 1), 3) if top else 0,
                                        "head": text[:160]}
                print(split, ri, out[f"{split}:{ri}"]["edition"], top, flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
