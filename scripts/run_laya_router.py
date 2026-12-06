"""Run the saved Laya checkpoint on a single prompt or a labeled TSV audit."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
import torch
from laya.common import QTYPES, ece_score, temp_bucket
from laya.train import calibration_records, encode_state, items_from_rows, load_checkpoint

if __package__:
    from .evaluate_laya import LABELS, QUESTION, QUESTION_ID
else:
    from evaluate_laya import LABELS, QUESTION, QUESTION_ID


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = ROOT / "results/laya_routing/c-20261115-finalist-02/final/final-inference"


def load_checkpoint_one_tensor_at_a_time(checkpoint):
    from safetensors import safe_open
    from transformers import AutoTokenizer
    from laya.agent import _fix_tokenizer_config
    from laya.common import build_model
    from laya.train import resolve_checkpoint_dir

    directory = Path(resolve_checkpoint_dir(str(checkpoint)))
    _fix_tokenizer_config(str(directory))
    config = json.loads((directory / "rl_agent_config.json").read_text(encoding="utf-8"))
    tokenizer = AutoTokenizer.from_pretrained(directory / "tokenizer")
    model = build_model(config, encoder_dir=str(directory / "encoder")).float()
    parameters = model.state_dict()

    # Read only one source tensor at a time and reuse the model's FP32 storage.
    with safe_open(directory / "model.safetensors", framework="pt", device="cpu", backend="pread") as weights:
        names = set(weights.keys())
        if names != parameters.keys():
            raise ValueError("Checkpoint tensor names do not match the Laya model.")
        with torch.no_grad():
            for name, target in parameters.items():
                source = weights.get_tensor(name)
                if source.shape != target.shape:
                    raise ValueError(f"Checkpoint tensor shape does not match: {name}")
                target.copy_(source)
                del source
    return model, tokenizer, config


class Router:
    def __init__(self, checkpoint, device, *, low_memory=False):
        loader = load_checkpoint_one_tensor_at_a_time if low_memory else load_checkpoint
        model, self.tokenizer, config = loader(str(checkpoint))
        self.device = torch.device(device)
        self.model = model.to(self.device).eval()
        self.lengths = (int(config["max_len"]), int(config["head_max_len"]))
        qtype = QTYPES["choice"]
        self.temperature = config["temperature_by_options"][temp_bucket(qtype, len(LABELS))]
        self.templates, skipped = items_from_rows(
            self.tokenizer,
            ({"state": "Routing audit", "questions": {QUESTION_ID: QUESTION},
              "expected": {QUESTION_ID: label}} for label in LABELS),
            *self.lengths,
        )
        from laya.common import build_head

        if skipped or len(self.templates) != len(LABELS) or any(
            row["target"].index(1.0) != i for i, row in enumerate(self.templates)
        ):
            raise ValueError("Checkpoint class ordering differs from the routing question")
        self.head_size = len(build_head(self.tokenizer, self.templates[0]["q"], self.lengths[1])[0]) + 1

    @torch.inference_mode()
    def logits(self, prompts):
        if any(not prompt.strip() for prompt in prompts):
            raise ValueError("Prompts must contain text")
        items = [
            {**self.templates[0], "state_ids": encode_state(self.tokenizer, prompt, self.lengths[0])}
            for prompt in prompts
        ]
        return self._score(items, 16)

    @torch.inference_mode()
    def route_states(self, states):
        if not states:
            return []
        items = [{**self.templates[0], "state_ids": state} for state in states]
        # Split the collected requests into batches that fit the padded token budget.
        longest = max(map(len, states)) + self.head_size
        batch_size = min(len(states), max(1, 30720 // longest))
        return [row["route"] for row in decisions(self._score(items, batch_size) / self.temperature)]

    def _score(self, items, batch_size):
        scores = [logits for _, logits, _, _ in calibration_records(
            self.model, self.tokenizer, items, self.device, *self.lengths, batch_size=batch_size,
        )]
        values = torch.from_numpy(np.asarray(scores, dtype=np.float32))
        if values.shape != (len(items), len(LABELS)) or not values.isfinite().all():
            raise ValueError("Unexpected routing logits")
        return values


def summarize(scores, targets):
    predictions = scores.argmax(dim=1)
    confidence = scores.softmax(dim=1).amax(dim=1)
    correct = predictions.eq(targets)
    size = len(LABELS)
    matrix = (targets * size + predictions).bincount(minlength=size * size).reshape(size, size)
    per_class = {}
    for i, name in enumerate(LABELS):
        true_positive = int(matrix[i, i])
        support, predicted = int(matrix[i].sum()), int(matrix[:, i].sum())
        per_class[name] = {
            "support": support,
            "precision": true_positive / predicted if predicted else 0.0,
            "recall": true_positive / support if support else 0.0,
            "f1": 2 * true_positive / (support + predicted) if support + predicted else 0.0,
        }
    return {
        "rows": len(targets),
        "correct": int(correct.sum()),
        "accuracy": float(correct.double().mean()),
        "cross_entropy": float(torch.nn.functional.cross_entropy(scores, targets)),
        "macro_f1": sum(row["f1"] for row in per_class.values()) / size,
        "ece": float(ece_score(confidence.numpy(), correct.numpy())),
        "mean_confidence": float(confidence.mean()),
        "errors_at_or_above_90_percent": int(((~correct) & (confidence >= 0.9)).sum()),
        "confusion_matrix": matrix.tolist(),
        "per_class": per_class,
    }


def decisions(scores):
    return [
        {"route": LABELS[int(row.argmax())],
         "confidence": float(row.max()),
         "probabilities": dict(zip(LABELS, row.tolist()))}
        for row in scores.softmax(dim=1)
    ]


def evaluate(router, path):
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    if not rows or len({row["id"] for row in rows}) != len(rows):
        raise ValueError("The audit requires nonempty data and unique IDs")
    targets = torch.tensor([LABELS.index(row["label"]) for row in rows])
    logits = router.logits([row["prompt"] for row in rows])
    scores = logits / router.temperature
    results = [{**row, **decision} for row, decision in zip(rows, decisions(scores))]
    hits = Counter(row["format"] for row in results if row["label"] == row["route"])
    totals = Counter(row["format"] for row in rows)
    return {
        "label_order": LABELS,
        "temperature": router.temperature,
        "uncalibrated": summarize(logits, targets),
        "calibrated": summarize(scores, targets),
        "by_format": {fmt: {"correct": hits[fmt], "rows": count} for fmt, count in totals.items()},
        "predictions": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--device", default="cpu")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--prompt", help="Text to route")
    source.add_argument("--file", type=Path, help="UTF-8 file containing one prompt")
    source.add_argument("--audit", type=Path, help="Labeled TSV with id, label, format, and prompt")
    parser.add_argument("--output", type=Path, help="Write the JSON output to this file")
    args = parser.parse_args()
    if args.device == "cpu":
        torch.set_num_threads(min(torch.get_num_threads(), 4))
    router = Router(args.checkpoint, args.device)
    if args.audit:
        result = evaluate(router, args.audit)
    else:
        prompt = args.file.read_text(encoding="utf-8-sig") if args.file else args.prompt
        result, = decisions(router.logits([prompt]) / router.temperature)
    output = json.dumps(result, indent=2, ensure_ascii=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
        print(args.output.resolve())
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
