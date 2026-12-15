"""Score zero-shot U.S. criminal and family law issue spotting on LegalBench."""

import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
from urllib.parse import urlencode
from urllib.request import Request, urlopen

DATASET = "nguha/legalbench"
SUBJECTS = ("learned_hands_crime", "learned_hands_family")
OLLAMA = "http://127.0.0.1:11434"


def read_json(url, payload=None, timeout=180):
    request = Request(
        url,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=timeout) as response:
        return json.load(response)


def examples(subject):
    offset = 0
    while True:
        for length in (100, 25, 25):
            query = urlencode(dict(
                dataset=DATASET, config=subject, split="test", offset=offset,
                length=length,
            ))
            try:
                page = read_json(f"https://datasets-server.huggingface.co/rows?{query}", timeout=25)
                break
            except TimeoutError as error:
                last_timeout = error
        else:
            raise RuntimeError(f"Dataset request timed out for {subject} at row {offset}") from last_timeout
        for item in page["rows"]:
            yield item["row_idx"], item["row"]
        offset += len(page["rows"])
        if offset >= page["num_rows_total"]:
            return
        if not page["rows"]:
            raise RuntimeError(f"Dataset response ended early for {subject}")


def sample_examples(rows, per_label):
    by_label = {"YES": [], "NO": []}
    for index, row in rows:
        by_label[row["answer"].strip().upper()].append((index, row))
    random = Random(42)
    return sorted(
        example
        for group in by_label.values()
        for example in random.sample(group, per_label)
    )


def score_example(model, row, instruction, num_ctx=4096):
    response = read_json(f"{OLLAMA}/api/chat", {
        "model": model, "stream": False, "think": False,
        "options": {"temperature": 0, "num_predict": 16, "num_ctx": num_ctx},
        "messages": [{"role": "user", "content":
                      "Answer with only Yes or No.\n\n"
                      + instruction.replace("{{text}}", row["text"])}],
    })["message"]["content"]
    answer = response.strip().upper().removesuffix(".")
    prediction = answer if answer in {"YES", "NO"} else None
    expected = row["answer"].strip().upper()
    if expected not in {"YES", "NO"}:
        raise ValueError(f"Unexpected LegalBench label {expected!r}")
    return dict(response=response, prediction=prediction, expected=expected,
                correct=prediction == expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="qwen3.5:2b")
    parser.add_argument("--subjects", nargs="+", choices=SUBJECTS, default=SUBJECTS)
    parser.add_argument("--per-label", type=int, help="Sample this many test rows per label and subject")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.per_label is not None and args.per_label < 1:
        parser.error("--per-label must be positive")

    models = read_json(f"{OLLAMA}/api/tags")["models"]
    model = next((item for item in models if item["name"] == args.model), None)
    if model is None:
        parser.error(f"{args.model} is missing from Ollama")
    metadata = read_json(f"https://huggingface.co/datasets/{DATASET}/resolve/main/task_metadata.json")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as output:
        for subject in args.subjects:
            total = correct = invalid = 0
            counts = Counter()
            hits = Counter()
            rows = examples(subject)
            if args.per_label is not None:
                rows = sample_examples(rows, args.per_label)
            for index, row in rows:
                result = score_example(args.model, row, metadata[subject]["instruction"])
                output.write(json.dumps(dict(
                    model=args.model, digest=model["digest"],
                    quantization=model["details"]["quantization_level"],
                    dataset=DATASET, split="test", subject=subject, index=index, **result,
                )) + "\n")
                output.flush()
                total += 1
                correct += result["correct"]
                invalid += result["prediction"] is None
                counts[result["expected"]] += 1
                hits[result["expected"]] += result["correct"]
            if not total:
                raise RuntimeError(f"No test rows for {subject}")
            print(f"{subject}: {correct}/{total} ({correct / total:.1%}), "
                  f"{invalid} invalid responses", flush=True)
            if len(counts) == 2:
                balanced = sum(hits[label] / count for label, count in counts.items()) / 2
                print(f"  Balanced accuracy: {balanced:.1%} ({dict(counts)})", flush=True)


if __name__ == "__main__":
    main()
