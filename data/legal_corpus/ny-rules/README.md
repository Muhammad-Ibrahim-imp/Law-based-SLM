# New York Rules Package

This directory contains a standalone package of captured New York Rules of Court, source manifests, and eligible section chunks. All builder inputs and preserved legacy section texts are included here.

From a fresh checkout, rebuild and validate the Part 205 section rows and package JSONL with:

```sh
python data/legal_corpus/ny-rules/205/build_history_coverage.py
python data/legal_corpus/ny-rules/205/build_chunks.py
python data/legal_corpus/ny-rules/rebuild.py
python data/legal_corpus/ny-rules/rebuild.py --check
```

The scripts use only the Python standard library and files within this directory. `rebuild.py` validates section content hashes, source snapshot hashes, required chunk fields, and duplicate IDs before creating `chunks.jsonl`. `--check` performs the same validation and confirms that the checked-in aggregate matches the deterministic rebuild.

Part 200 pending chunks are included as an acquisition output with their capture and inventory; Part 205 pending chunks can be regenerated from the captured Part page and manifest. The separate broader-corpus merge helper is outside this package because it depends on the project ingestion module and the broader corpus.
