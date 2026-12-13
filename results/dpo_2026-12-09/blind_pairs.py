"""Create blinded Phase 3 packets from the saved SFT samples for one round."""
import argparse
import hashlib
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent


def records(path):
    for line in path.read_bytes().splitlines():
        if line.strip():
            yield json.loads(line)


def final_answer(generation):
    _, boundary, answer = generation.partition("</think>")
    return answer.split("<|im_end|>", 1)[0].strip() if boundary else ""


def available_mapping(folder):
    complete = folder / "sealed_mapping.jsonl"
    if complete.exists():
        return list(records(complete))
    return [row for path in sorted((folder / "sealed_packets").glob("*.jsonl")) for row in records(path)]


def write_jsonl(path, rows):
    data = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode()
    if path.exists():
        if path.read_bytes() != data:
            raise RuntimeError(f"Existing packet differs: {path}")
    else:
        temp = path.with_suffix(".tmp")
        temp.write_bytes(data)
        temp.replace(path)


def prepare(domain, round_number, input_path, partial=False):
    if input_path:
        questions = {q["id"]: q for q in records(input_path)}
        ids = sorted(questions)
    else:
        # Fix packet boundaries using every confirmed tie, even while its replacement is being authored.
        assert round_number > 0
        previous = HERE / "judging" / domain / f"round_{round_number-1:02}"
        mapping = list(records(previous / "sealed_mapping.jsonl"))
        verdicts = [r for p in (previous / "grades").glob("*.jsonl") for r in records(p)]
        assert len(mapping) == len(verdicts) and {r["blind_id"] for r in mapping} == {r["blind_id"] for r in verdicts}
        ids = sorted(f"{domain[:2].upper()}-R{round_number:02}-{int(r['blind_id'].split('-')[-1]):04}"
                     for r in verdicts if r["winner"] == "tie")
        questions = {r["id"]: r for p in (HERE / "replacements" / domain).glob("*.jsonl") for r in records(p)}
        if not partial:
            assert set(ids) <= questions.keys()
    generations = {}
    for path in sorted((HERE / "samples" / domain).glob("*/*.jsonl")):
        for row in records(path):
            ident = row["id"]
            if ident in questions:
                if ident in generations and row != generations[ident]:
                    raise ValueError(f"Conflicting samples: {ident}")
                generations[ident] = row
    assert ids and (partial or set(ids) <= generations.keys()), "Round has missing responses"
    seed = int.from_bytes(hashlib.sha256(f"blind/{domain}/{round_number}/20261209".encode()).digest(), "big")
    rng = random.Random(seed)
    for start in range(0, len(ids), 25):
        block = ids[start:start+25]
        rng.shuffle(block)
        ids[start:start+25] = block
    directory = HERE / "judging" / domain / f"round_{round_number:02}"
    directory.mkdir(parents=True, exist_ok=True)
    mapping, packets = [], {}
    for i, ident in enumerate(ids):
        order = [0, 1]
        rng.shuffle(order)
        if ident not in generations:
            continue
        q, raw = questions[ident], generations[ident]
        assert raw["rendered_prompt"].count(q["prompt"]) == 1 and len(raw["samples"]) == 2
        blind_id = f"{domain[0]}{round_number:02}-{i+1:05}"
        packet = dict(blind_id=blind_id, type=q["type"], prompt=q["prompt"], key=q["expected_answer"],
                      governing_law=q["governing_law"], source_url=q["source_url"])
        for label, idx in zip(("A", "B"), order, strict=True):
            sample = raw["samples"][idx]
            packet[label] = dict(final_answer=final_answer(sample["text"]),
                                 generated_text=sample["text"], finish_reason=sample["finish_reason"])
        packets[i] = packet
        mapping.append(dict(blind_id=blind_id, prompt_id=ident, A=order[0], B=order[1],
                            sample_hashes=[hashlib.sha256(s["text"].encode()).hexdigest() for s in raw["samples"]]))
    if len(packets) == len(ids):
        write_jsonl(directory / "sealed_mapping.jsonl", mapping)
    indexed_mapping = {row["blind_id"]: row for row in mapping}
    for i in range(0, len(ids), 25):
        block = range(i, min(i+25, len(ids)))
        if all(k in packets for k in block):
            filename = f"packet_{i//25+1:03}.jsonl"
            (directory / "sealed_packets").mkdir(exist_ok=True)
            write_jsonl(directory / "sealed_packets" / filename,
                        [indexed_mapping[packets[k]["blind_id"]] for k in block])
            write_jsonl(directory / filename, [packets[k] for k in block])
    print(len(packets), "pairs in", directory)


if __name__ == "__main__":
    assert final_answer("unfinished") == "" and final_answer("x</think>y<|im_end|>") == "y"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain", choices=("criminal", "family"))
    parser.add_argument("round", type=int)
    parser.add_argument("inputs", type=Path, nargs="?")
    parser.add_argument("--partial", action="store_true")
    args = parser.parse_args()
    prepare(args.domain, args.round, args.inputs, args.partial)
