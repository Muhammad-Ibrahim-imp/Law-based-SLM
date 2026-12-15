"""Score remaining family law rows on a Modal GPU."""

import json
from pathlib import Path
import subprocess
from time import sleep
from urllib.error import HTTPError, URLError

import modal

app = modal.App("qwen35-family-law")
image = (
    modal.Image.from_registry("ollama/ollama:latest", add_python="3.12")
    .entrypoint([])
    .add_local_file(str(Path(__file__).with_name("evaluate_ollama_law.py")), "/root/evaluate_ollama_law.py")
)


@app.function(image=image, gpu="L4", timeout=7200)
def evaluate(done: list[int], digest: str):
    import evaluate_ollama_law as evaluator

    server = subprocess.Popen(["ollama", "serve"])
    try:
        for _ in range(60):
            try:
                evaluator.read_json(f"{evaluator.OLLAMA}/api/tags", timeout=3)
                break
            except (URLError, TimeoutError):
                sleep(1)
        else:
            raise RuntimeError("Ollama did not start")
        subprocess.run(["ollama", "pull", "qwen3.5:2b"], check=True)
        models = evaluator.read_json(f"{evaluator.OLLAMA}/api/tags")["models"]
        if not any(model["digest"] == digest for model in models):
            raise RuntimeError("GPU model digest differs from the CPU run")

        completed = set(done)
        subject = "learned_hands_family"
        metadata = evaluator.read_json(
            f"https://huggingface.co/datasets/{evaluator.DATASET}/resolve/main/task_metadata.json"
        )
        for index, row in evaluator.examples(subject):
            if index in completed:
                continue
            try:
                result = evaluator.score_example("qwen3.5:2b", row, metadata[subject]["instruction"])
            except HTTPError as error:
                detail = error.read().decode()
                if error.code != 400 or "prompt is longer than" not in detail:
                    raise RuntimeError(f"Ollama row {index}: {detail}") from None
                result = evaluator.score_example(
                    "qwen3.5:2b", row, metadata[subject]["instruction"], num_ctx=32768,
                )
                result["num_ctx"] = 32768
            yield json.dumps(dict(
                model="qwen3.5:2b", digest=digest, quantization="Q8_0",
                dataset=evaluator.DATASET, split="test", subject=subject, index=index, **result,
            ))
    finally:
        server.terminate()
        server.wait()


@app.local_entrypoint()
def main():
    directory = Path("results/qwen35_law")
    source = directory / "legalbench-2b-full.jsonl"
    output = directory / "legalbench-2b-family-gpu.jsonl"
    rows = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines()]
    done = [row["index"] for row in rows if row["subject"] == "learned_hands_family"]
    assert len(done) == len(set(done))
    if output.exists():
        done.extend(json.loads(line)["index"] for line in output.read_text(encoding="utf-8").splitlines())
    with output.open("a", encoding="utf-8") as predictions:
        for prediction in evaluate.remote_gen(done, rows[0]["digest"]):
            predictions.write(prediction + "\n")
            predictions.flush()
