"""Build an immutable FTS5 index for explicitly opted-in hybrid retrieval."""
import argparse
import json
from pathlib import Path

from legal_rag.hybrid_fts import build_index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build_index(args.corpus, args.output), indent=2))


if __name__ == "__main__":
    main()
