"""Export the two released prompt sets, with model-facing text and private keys separated."""
import hashlib
import json
from collections import Counter
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
DESTINATION = HERE / "real" / "final"
REMOTE = "rft-batch07/real-cases-v1/reviewed"
TYPE_MIX = {"answerable": 325, "missing_fact": 175}
PUBLIC = ("id", "domain", "type", "jurisdiction", "decision_date", "citation", "source_url", "prompt")


def encode(rows):
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode()


def export():
    volume = modal.Volume.from_name("law-slm-training")
    dataset = {}
    for domain in ("family", "criminal"):
        content = b"".join(volume.read_file(f"{REMOTE}/{domain}_prompts.jsonl"))
        rows = list(map(json.loads, content.splitlines()))
        assert len({row["id"] for row in rows}) == len({row["prompt"] for row in rows}) == len(rows) == 500
        assert Counter(row["type"] for row in rows) == TYPE_MIX
        assert all(row["domain"] == domain and row["independent_review_revision"] and row["source_url"]
                   for row in rows)
        assert Counter(row["type"] for row in rows[:100]) == {"answerable": 65, "missing_fact": 35}
        assert Counter(row["type"] for row in rows[:250]) == {"answerable": 163, "missing_fact": 87}
        assert {(row["jurisdiction"], row["type"]) for row in rows} == {
            (jurisdiction, kind) for jurisdiction in ("New York", "United States") for kind in TYPE_MIX
        }
        dataset[domain] = rows

    DESTINATION.mkdir(parents=True, exist_ok=True)
    inventory = {"modal_volume": "law-slm-training", "modal_directory": REMOTE, "domains": {}}
    for domain, rows in dataset.items():
        public = [{key: row[key] for key in PUBLIC} for row in rows]
        private = [{key: value for key, value in row.items() if key not in set(PUBLIC) - {"id"}} for row in rows]
        names = {f"{domain}_prompts.jsonl": encode(public), f"{domain}_grading_keys.jsonl": encode(private)}
        for name, payload in names.items():
            path = DESTINATION / name
            temporary = path.with_suffix(".tmp")
            temporary.write_bytes(payload)
            temporary.replace(path)
        inventory["domains"][domain] = {
            "rows": len(rows), "types": TYPE_MIX, "jurisdictions": Counter(row["jurisdiction"] for row in rows),
            "sha256": {name: hashlib.sha256(payload).hexdigest() for name, payload in names.items()},
        }
    (DESTINATION / "manifest.json").write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(inventory, indent=2))


if __name__ == "__main__":
    export()
