"""Build two reproducible Sol input queues from a pinned Astra dataset snapshot."""
import json
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from uuid import uuid4

from teacher_helper import SENTINEL, dumps, effective, norm, sha256, squash

DOMAINS = ("criminal", "family")


def fingerprint(text):
    return sha256(squash(unicodedata.normalize("NFC", text)))


def clean(text):
    return norm(text.strip().lstrip("\ufeff"))


def source_versions(snapshot):
    blobs = getattr(snapshot, "blobs", {})
    return [(p, blobs.get(p) or snapshot.revision) for p in sorted(snapshot.files)
            if p.startswith(("outputs/", "queues/")) and p.endswith(".jsonl")]


def queue_stamp(versions, model):
    return sha256(dumps(["astra-queues-v2", model, versions]))[:24]


def prepare_queues(snapshot, work, model):
    """Return a directory with family.jsonl, criminal.jsonl and their provenance audit."""
    versions = source_versions(snapshot)
    logs = [p for p, _ in versions if p.startswith("outputs/")]
    queues = [p for p, _ in versions if p.startswith("queues/")]
    if not logs or not queues:
        raise ValueError("The dataset must contain Astra output logs and original case queues.")
    stamp = queue_stamp(versions, model)
    parent = Path(work) / "astra-queues"
    target = parent / stamp
    if (target / "audit.json").is_file():
        return target
    history = defaultdict(list)
    counts = Counter()
    excluded = []
    reviews = []

    def exclude(reason, domain, doc_id, **details):
        counts[reason] += 1
        excluded.append(dict(reason=reason, domain=domain, doc_id=doc_id, **details))

    for path in logs:
        for line, row in enumerate(snapshot.records(path), 1):
            counts["input_log_rows"] += 1
            domain, doc = row.get("domain"), row.get("doc_id")
            if domain not in DOMAINS or not isinstance(doc, str) or not doc.strip():
                exclude("invalid_identity", domain, doc, path=path, line=line)
                continue
            if any(k not in row for k in ("status", "response_sha256")):
                raise ValueError(f"Missing Astra history fields in {path} line {line}")
            history[domain, doc].append(dict(row, output_file=path, output_line=line))

    traces = {}
    for key, events in history.items():
        events.sort(key=lambda r: (r.get("timestamp_utc", ""), r["output_file"], r["output_line"]))
        trace = effective(events).get(key[1])
        counts["superseded_or_bad_log_rows"] += len(events) - int(trace is not None)
        if trace is None:
            exclude("no_active_trace", *key)
            continue
        response = trace.get("response")
        if trace["status"] != "ok":
            exclude("status_" + str(trace["status"]), *key)
        elif trace.get("model") != model:
            exclude("unverified_model", *key, model=trace.get("model"), path=trace["output_file"])
        elif not isinstance(response, str) or clean(response) in ("", "READY", SENTINEL) or "\x00" in response:
            exclude("invalid_response", *key)
        elif sha256(response) != trace["response_sha256"]:
            exclude("response_hash_mismatch", *key)
        else:
            traces[key] = trace

    cases, invalid = {}, set()
    for path in queues:
        for row in snapshot.records(path):
            key = (row.get("domain"), row.get("doc_id"))
            if key not in traces or key in invalid:
                continue
            raw = row.get("text")
            if not isinstance(raw, str) or not clean(raw) or "\x00" in raw or sha256(raw) != row.get("text_sha256"):
                exclude("invalid_case_or_hash", *key, path=path)
                invalid.add(key)
                continue
            previous = cases.get(key)
            if previous:
                if fingerprint(previous["text"]) != fingerprint(raw):
                    exclude("conflicting_opinions_for_id", *key, path=path)
                    invalid.add(key)
                else:
                    counts["overlapping_source_queue_rows"] += 1
                continue
            cases[key] = dict(row, text=clean(raw), queue_file=path)

    groups = defaultdict(list)
    ids = defaultdict(set)
    for key, trace in traces.items():
        if key in invalid:
            continue
        if key not in cases:
            exclude("missing_opinion", *key, path=trace["output_file"])
            continue
        case = cases[key]
        if squash(trace["response"]) in squash(case["text"]):
            exclude("response_copied_from_opinion", *key)
            continue
        digest = fingerprint(case["text"])
        groups[digest].append(key)
        ids[key[1]].add(key[0])

    reasoning = defaultdict(set)
    for digest, keys in groups.items():
        for key in keys:
            reasoning[fingerprint(traces[key]["response"])].add(digest)
    kept = []
    for digest, keys in groups.items():
        if len({domain for domain, _ in keys}) > 1 or any(len(ids[doc]) > 1 for _, doc in keys):
            for key in keys:
                exclude("conflicting_domains", *key)
            continue
        usable = []
        for key in keys:
            if len(reasoning[fingerprint(traces[key]["response"])]) > 1:
                exclude("same_reasoning_different_opinions", *key)
            else:
                usable.append(key)
        if usable:
            canonical, *duplicates = sorted(usable, key=lambda k: (bool(traces[k].get("warnings")), k[1]))
            kept.append(canonical)
            for key in duplicates:
                exclude("duplicate_opinion", *key, retained_id=canonical[1])

    parent.mkdir(parents=True, exist_ok=True)
    stage = parent / f".{stamp}-{uuid4().hex}"
    stage.mkdir()
    try:
        for domain in DOMAINS:
            with (stage / f"{domain}.jsonl").open("w", encoding="utf-8", newline="\n") as out:
                selected = sorted((k for k in kept if k[0] == domain), key=lambda k: (cases[k].get("rank", 0), k[1]))
                counts[f"kept_{domain}"] = len(selected)
                for key in selected:
                    case, trace = cases[key], traces[key]
                    if trace.get("warnings"):
                        reviews.append({"domain": domain, "doc_id": key[1], "warnings": trace["warnings"]})
                    response = clean(trace["response"])
                    out.write(dumps({"case": dict(case, source_text_sha256=case["text_sha256"],
                                                  text_sha256=sha256(case["text"])),
                                     "astra": dict(trace, response=response, response_sha256=sha256(response),
                                                   source_response_sha256=trace["response_sha256"])}))
        audit = {"source_repo": snapshot.repo, "source_revision": snapshot.revision, "source_files": versions,
                 "counts": counts, "excluded": excluded, "retained_with_warnings": reviews}
        (stage / "audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
        try:
            stage.rename(target)
        except OSError:
            if not (target / "audit.json").is_file():
                raise
    finally:
        if stage.exists():
            for name in ("family.jsonl", "criminal.jsonl", "audit.json"):
                (stage / name).unlink(missing_ok=True)
            stage.rmdir()
    return target
