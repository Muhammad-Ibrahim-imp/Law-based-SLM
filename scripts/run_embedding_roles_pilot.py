"""Compare Nomic role prefixes on 16 independently worded, corpus-sourced dev queries."""
import argparse
import hashlib
import json
import math
import random
from pathlib import Path

from scripts.nomic_role_encoder import NomicRoleEmbeddingEncoder
from legal_rag.search import OllamaEmbeddingEncoder, _chunk_text


# Independently authored; none contains a citation, section number, or copied source sentence.
PILOT = [
    ("criminal", "N.Y. Penal Law § 155.25", "How does New York define stealing property for a lower-level theft charge?"),
    ("criminal", "N.Y. Penal Law § 120.00", "What kinds of intent or injury can make an attack a third-degree assault?"),
    ("criminal", "N.Y. Penal Law § 160.05", "When can taking property by force amount to robbery in the third degree?"),
    ("criminal", "N.Y. Penal Law § 140.20", "What must someone intend when entering a building unlawfully to commit another crime?"),
    ("criminal", "N.Y. Penal Law § 145.00", "When does damaging someone else's property count as criminal mischief?"),
    ("criminal", "N.Y. Penal Law § 190.25", "What conduct can amount to criminal impersonation rather than ordinary misrepresentation?"),
    ("criminal", "N.Y. Penal Law § 215.50", "What conduct can lead to a criminal contempt charge for defying a court directive?"),
    ("criminal", "N.Y. Penal Law § 170.20", "When is possessing or presenting a forged writing with intent to deceive a crime?"),
    ("family", "N.Y. Fam. Ct. Act § 413", "How does the court determine each parent's share of routine financial support for a child?"),
    ("family", "N.Y. Dom. Rel. Law § 240", "What does a New York judge weigh when deciding where a child will live and how parents share time?"),
    ("family", "N.Y. Fam. Ct. Act § 812", "Which disputes involving family or household members can be handled as family offenses?"),
    ("family", "N.Y. Fam. Ct. Act § 413-a", "How can a parent request a periodic cost-of-living review for a support order handled through public assistance or collection services?"),
    ("family", "N.Y. Fam. Ct. Act § 651", "When may Family Court decide custody or visitation after a higher court sends it the case?"),
    ("family", "N.Y. Dom. Rel. Law § 236", "How may a divorcing court divide marital property or provide support between spouses?"),
    ("family", "N.Y. Fam. Ct. Act § 454", "What can happen if a parent fails to comply with an order to provide support?"),
    ("family", "N.Y. Fam. Ct. Act § 846-a", "What enforcement options apply when someone breaches a family court protection order?"),
]


def _norm(vector):
    length = math.sqrt(sum(value * value for value in vector))
    if not length:
        raise ValueError("embedding returned a zero vector")
    return [value / length for value in vector]


def _metrics(query_vectors, doc_vectors, target_indexes):
    docs = [_norm(vector) for vector in doc_vectors]
    ranks = []
    for query, target in zip(query_vectors, target_indexes):
        query = _norm(query)
        scores = [sum(a * b for a, b in zip(query, doc)) for doc in docs]
        score = scores[target]
        ranks.append(1 + sum(other > score or (other == score and i < target)
                             for i, other in enumerate(scores)))
    return {"n": len(ranks), "mrr": sum(1 / rank for rank in ranks) / len(ranks),
            "recall_at_1": sum(rank == 1 for rank in ranks) / len(ranks),
            "recall_at_5": sum(rank <= 5 for rank in ranks) / len(ranks),
            "median_rank": sorted(ranks)[len(ranks) // 2]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=Path(
        "data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b_romualdo_correction/parent_plus_chart_and_ny_sos_2b.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("experiments/reports/nomic_role_pilot_2026-12-09.json"))
    parser.add_argument("--legacy-cache", type=Path, default=Path("production-data/embedding-cache.sqlite3"))
    parser.add_argument("--role-cache", type=Path, default=Path("production-data/nomic-role-embeddings.sqlite3"))
    parser.add_argument("--revision", required=True, help="Exact Ollama model digest")
    parser.add_argument("--seed", type=int, default=641)
    parser.add_argument("--distractors-per-domain", type=int, default=56)
    args = parser.parse_args()
    if not 52 <= args.distractors_per_domain <= 72:
        parser.error("--distractors-per-domain must keep the candidate pool between 120 and 160")
    raw = args.corpus.read_bytes()
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    target_rows = []
    for domain, citation, _query in PILOT:
        matches = [row for row in rows if row.get("citation") == citation and row.get("domain") == domain
                   and row.get("status") not in {"repealed", "overruled"}]
        if not matches:
            raise ValueError(f"source corpus has no active {domain} authority {citation}")
        row = matches[0]
        if not row.get("source_url", "").startswith("https://www.nysenate.gov/legislation/laws/"):
            raise ValueError(f"pilot target is not a verified NY Senate law source: {citation}")
        target_rows.append(row)
    target_ids = {row["chunk_id"] for row in target_rows}
    target_citations = {row["citation"] for row in target_rows}
    candidates = {"criminal": [], "family": []}
    for row in rows:
        domain = row.get("domain")
        if (domain in candidates and row.get("chunk_id") not in target_ids
                and row.get("citation") not in target_citations
                and row.get("status") not in {"repealed", "overruled"}
                and row.get("layer") in {"statute", "statutes", "rule", "rules", "procedure"}
                and row.get("text", "").strip()):
            candidates[domain].append(row)

    rng = random.Random(args.seed)
    pools, domain_queries = {}, {}
    for domain in candidates:
        target_pairs = [(row, query) for (item_domain, _citation, query), row in zip(PILOT, target_rows)
                        if item_domain == domain]
        distractors = rng.sample(candidates[domain], args.distractors_per_domain)
        pools[domain] = [row for row, _ in target_pairs] + distractors
        domain_queries[domain] = [(query, index) for index, (_row, query) in enumerate(target_pairs)]

    legacy = OllamaEmbeddingEncoder(model="nomic-embed-text", revision=args.revision,
                                   cache_path=str(args.legacy_cache))
    roles = NomicRoleEmbeddingEncoder(model="nomic-embed-text", revision=args.revision,
                                      cache_path=str(args.role_cache))
    doc_texts = {domain: [_chunk_text(row) for row in pool] for domain, pool in pools.items()}
    legacy_keys = [legacy._cache_key(text) for texts in doc_texts.values() for text in texts]
    missing = set(legacy_keys) - legacy._read_cache(legacy_keys).keys()
    if missing:
        raise RuntimeError(f"legacy cache is missing {len(missing)} sampled document vectors; refusing a full re-embed")
    legacy_docs = {domain: legacy.encode_many(texts) for domain, texts in doc_texts.items()}
    role_docs = {domain: roles.encode_many(texts) for domain, texts in doc_texts.items()}
    queries = [query for _domain, _citation, query in PILOT]
    legacy_queries = legacy.encode_many(queries)
    role_queries = roles.encode_queries(queries)

    metrics = {}
    for domain in pools:
        query_indexes = [i for i, item in enumerate(PILOT) if item[0] == domain]
        target_indexes = [i - query_indexes[0] for i in query_indexes]
        metrics[domain] = {
            "legacy_doc_legacy_query": _metrics([legacy_queries[i] for i in query_indexes], legacy_docs[domain], target_indexes),
            "role_doc_role_query": _metrics([role_queries[i] for i in query_indexes], role_docs[domain], target_indexes),
            "role_doc_legacy_query": _metrics([legacy_queries[i] for i in query_indexes], role_docs[domain], target_indexes),
            "legacy_doc_role_query": _metrics([role_queries[i] for i in query_indexes], legacy_docs[domain], target_indexes),
        }

    result = {"purpose": "small source-verified retrieval development pilot; no answer generation",
        "gold_used": False, "frozen_gold_used": False, "active_index_mutated": False,
        "query_count": len(PILOT), "candidate_authorities": {d: len(rows) for d, rows in pools.items()},
        "seed": args.seed, "corpus_path": args.corpus.as_posix(),
        "corpus_sha256": hashlib.sha256(raw).hexdigest(), "model": legacy.model,
        "model_revision": args.revision, "role_preprocessing_revision": roles.preprocessing_revision,
        "method": "cosine-normalized dense ranking; same-domain target plus fixed distractors; paired cross-role metrics",
        "metrics": metrics,
        "queries": [{"domain": domain, "prompt": query, "target_citation": citation,
                     "target_status": row.get("status"),
                     "source_name": row.get("source_name"), "source_url": row["source_url"],
                     "source_chunk_id": row["chunk_id"],
                     "source_text_sha256": hashlib.sha256(row["text"].encode("utf-8")).hexdigest()}
                    for (domain, citation, query), row in zip(PILOT, target_rows)],
        "limitations": ["Small development probe with manually authored, authority-specific queries; not a broad benchmark.",
                        "Synthetic query prompts do not measure legal answer correctness.",
                        "The sample is not representative of the frozen evaluation set."]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
