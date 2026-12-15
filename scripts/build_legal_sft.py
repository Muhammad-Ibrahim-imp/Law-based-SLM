"""Build conservative format examples from captured legal retrieval results."""

import argparse
import hashlib
import json
from pathlib import Path


SYSTEM = (
    "Answer only from the supplied retrieved legal text. Cite each legal claim. "
    "If the text is insufficient, say so. Organize the response as Rule, How it applies, "
    "Next steps, Citations, and include the legal information notice."
)
NOTICE = "This is legal information, not legal advice."
STATES = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())


def make_example(row):
    question = row["question"].strip()
    chunks = row["chunks"]
    state, domain = row["state"], row["domain"]
    allowed_states = {state, "federal"} | ({row["secondary_state"]} if row.get("secondary_state") else set())
    if state not in STATES or domain not in {"family", "criminal"} or not question or not chunks:
        raise ValueError("Each example needs a valid state, domain, question, and retrieved source.")
    for chunk in chunks:
        required = ("state", "domain", "citation", "source_url", "text", "content_hash")
        if any(not str(chunk.get(key, "")).strip() for key in required):
            raise ValueError("Every retrieved source must include provenance and text metadata.")
        if not chunk["source_url"].startswith("https://"):
            raise ValueError("Legal source URLs must use HTTPS.")
        if chunk["state"] not in allowed_states or chunk["domain"] not in {domain, "both"}:
            raise ValueError("A retrieved source is outside the selected jurisdiction or domain.")
        if hashlib.sha256(chunk["text"].strip().encode("utf-8")).hexdigest() != chunk["content_hash"]:
            raise ValueError("Retrieved text hash does not match the source record.")
    primary = chunks[0]
    reference = f"[1] {primary['citation']} ({primary['source_url']})"
    answer = (
        f"Rule: {primary['text'].strip()} [1]\n\n"
        "How it applies: The retrieved text is relevant, but case-specific application "
        "depends on facts not provided.\n\n"
        "Next steps: Check the current official source and the applicable court procedure.\n\n"
        f"Citations: {reference}\n\n{NOTICE}"
    )
    context = "\n\n".join(
        f"[{index}] {chunk['citation']} | {chunk['source_url']}\n{chunk['text'].strip()}"
        for index, chunk in enumerate(chunks[:5], 1)
    )
    return {
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Retrieved sources:\n{context}\n\nQuestion: {question}"},
            {"role": "assistant", "content": answer},
        ],
        "sources": [{key: chunk[key] for key in
                     ("state", "domain", "citation", "source_url", "content_hash")}
                    for chunk in chunks[:5]],
    }


def build(source: Path, destination: Path):
    count = 0
    with source.open(encoding="utf-8") as incoming, destination.open("x", encoding="utf-8") as outgoing:
        for line_number, line in enumerate(incoming, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                outgoing.write(json.dumps(make_example(row), ensure_ascii=False) + "\n")
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
                raise ValueError(f"Invalid retrieval row at line {line_number}: {error}") from error
            count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSONL export of retrieved real chunks")
    parser.add_argument("output", type=Path, help="New JSONL output path (must not exist)")
    args = parser.parse_args()
    print(f"Wrote {build(args.input, args.output)} grounded examples to {args.output}")


if __name__ == "__main__":
    main()
