"""Load the preserved checkpoint and verify both readouts offline."""

import json
import os
import sys
from pathlib import Path

import laya
import torch
from laya.common import collate_items

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "code"))
from evaluate_laya import LABELS, QUESTION, QUESTION_ID, encode_rows
from laya_routing_pilot import LegalHead, extract_features


def main():
    os.environ["HF_HUB_OFFLINE"] = "1"
    agent = laya.Agent(str(ROOT / "stock"), device="cpu")
    agent.model.eval().requires_grad_(False)
    head = LegalHead(agent.model).eval()
    checkpoint = torch.load(ROOT / "previous_run/latest.pt", weights_only=True, map_location="cpu")
    head.load_state_dict(checkpoint["head"], strict=True)
    fixtures = [
        {"prompt": "Can I appeal a criminal conviction after sentencing?", "label": "Criminal Law"},
        {"prompt": "How can I request a change to my existing child custody order?", "label": "Family Law"},
        {"prompt": "How might pending criminal charges affect a child custody case?", "label": "Both"},
        {"prompt": "How do I adjust the volume on a Bluetooth speaker?", "label": "None"},
    ]
    stock = agent.predict_batch([row["prompt"] for row in fixtures], {QUESTION_ID: QUESTION})
    rows = list(encode_rows(agent, fixtures))
    batch = collate_items(rows, agent.tok.pad_token_id)
    with torch.inference_mode():
        logits = head(extract_features(agent, batch))
        probabilities = logits.softmax(dim=-1)
    if not logits.isfinite().all() or not torch.allclose(probabilities.sum(dim=-1), torch.ones(len(rows))):
        raise RuntimeError("Preserved head returned invalid probabilities")
    results = [
        {"expected": fixture["label"], "stock": result["answers"][QUESTION_ID]["probabilities"],
         "legal_head": dict(zip(LABELS, probs.tolist())),
         "legal_logits": dict(zip(LABELS, scores.tolist()))}
        for fixture, result, probs, scores in zip(fixtures, stock, probabilities, logits, strict=True)
    ]
    print(json.dumps({"step": checkpoint["step"], "rows": checkpoint["rows"], "fixtures": results}, indent=2))


if __name__ == "__main__":
    main()
