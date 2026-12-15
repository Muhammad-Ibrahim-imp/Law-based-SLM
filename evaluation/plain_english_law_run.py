"""Generate plain-English answers using the verified Modal deployment."""

import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "results" / "legal_benchmarks"))

SYSTEM = (
    "Help a member of the public understand a U.S. legal question. Answer in plain English. "
    "For a decided case, state the court's outcome and explain how the law applied to the facts. "
    "If a personal outcome depends on missing facts, explain what is uncertain and ask a focused question. "
    "Do not invent authorities, facts, or rulings. Aim for under 200 words."
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cases", type=Path, default=HERE / "plain_english_law_cases.jsonl")
    parser.add_argument("--ollama-base", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    cases = [json.loads(line) for line in args.cases.read_text(encoding="utf-8").splitlines()]
    if args.ollama_base:
        names = ("base-ollama-q8",)
    else:
        import modal
        from modal_harvey_lab import MODELS

        if os.environ.get("MODAL_PROFILE") not in {"ariaz-bscs21seecs", "eldrago1029", "abdulrehmanriaz299"}:
            parser.error("Select an existing verified Modal deployment profile")
        deployment = modal.Cls.from_name("law-slm-harvey-lab", "Inference")
        names = MODELS

    def generate(model):
        output = args.output / f"{model}.json"
        if output.is_file():
            saved = json.loads(output.read_bytes())
            assert [r["case_id"] for r in saved] == [r["id"] for r in cases]
            return
        inference = None if args.ollama_base else deployment(model_name=model)
        rows = []
        for case in cases:
            messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": case["question"]}]
            if inference is None:
                body = {"model": "qwen3.5:2b", "messages": messages, "stream": False, "think": False,
                        "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 768,
                                    "presence_penalty": 0}}
                request = Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(),
                                  {"Content-Type": "application/json"})
                with urlopen(request, timeout=300) as response:
                    choice = json.load(response)
                choice["finish_reason"] = choice["done_reason"]
            else:
                choice = inference.chat.remote(messages, [], 0.0)["choices"][0]
            rows.append({"case_id": case["id"], "answer": choice["message"].get("content") or "",
                         "finish_reason": choice["finish_reason"]})
        temporary = output.with_suffix(".partial")
        temporary.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
        temporary.replace(output)
        print(f"{model}: {len(rows)} answers saved", flush=True)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(generate, names))


if __name__ == "__main__":
    main()
