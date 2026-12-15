# Grounded legal response SFT data

`scripts/build_legal_sft.py` converts saved retrieval results to JSONL chat records. It copies the first retrieved chunk verbatim into the `Rule` section, carries its citation and HTTPS source URL, and includes the other retrieved chunks as context. The rest of the answer is fixed format guidance and does not add legal rules.

## Input

One JSON object per line:

```json
{"state":"CA","domain":"family","question":"What does this section say?","chunks":[{"state":"CA","domain":"family","citation":"Example Code § 1","source_url":"https://leginfo.legislature.ca.gov/…","text":"Verbatim text from the official source.","content_hash":"<sha256 of exact text>"}]}
```

Each chunk must also carry `state`, `domain`, `citation`, `source_url`, `text`, and the SHA-256 hash of its exact text. The script rejects chunks outside the selected state/secondary/federal scope or legal domain. Use only chunks present in the versioned, audited retrieval corpus. Questions should be reviewed and anonymized before export; do not use private user conversations as training data.

## Build

```powershell
python scripts/build_legal_sft.py retrieval-export.jsonl legal-sft.jsonl
```

The output path must not already exist. Each output line has a Qwen-compatible `messages` array and `sources` provenance records. Examples are format demonstrations, not gold legal answers. Review every source/version and answer before fine-tuning; the generated generic application and next-step text should not be treated as legal advice.
