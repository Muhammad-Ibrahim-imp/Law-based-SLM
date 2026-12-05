"""Run real Ollama/Qwen requests through the production guest-message API."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

from fastapi.testclient import TestClient

from production.app import create_app
from production.config import Settings
from production.inference import LocalModels


BASE = "https://live-check.example.test"
CASES = [
    ("ny_statute", "In New York family court, what safeguards apply before a juvenile may waive counsel under Family Court Act § 249-a?", "NY", "family", "statutes", "NY"),
    ("ny_rules_only", "In New York Family Court, what does NY rule 205.43 require about procedure?", "NY", "family", "rules", "NY"),
    ("federal_statute", "For a federal criminal prosecution, what does 18 U.S.C. § 111 prohibit?", "NY", "criminal", "statutes", "federal"),
    ("federal_rules_only", "In federal court, what does FRE 801 define as hearsay?", "NY", "criminal", "rules", "federal"),
    ("no_coverage_refusal", "Under California law, what does Penal Code § 99999 require?", "CA", "criminal", None, None),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--collection", required=True, help="Versioned snapshot name; the active alias is not used")
    parser.add_argument("--qdrant", type=Path, default=Path("production-data/legal-qdrant"))
    parser.add_argument("--output", type=Path, default=Path("reports/legal_rag/live_api_e2e.json"))
    args = parser.parse_args()
    manifest_path = args.qdrant / "manifests" / f"{args.collection}.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    settings = Settings(BASE, "", "", Path("production-data/live-api-test.sqlite3"),
        qdrant_collection=args.collection, qdrant_path=args.qdrant,
        embedding_revision=manifest.get("model_digest", "tag"))
    models = LocalModels(settings)
    with urlopen(settings.ollama_origin + "/api/tags", timeout=10) as response:
        installed_models = json.load(response)["models"]
    with urlopen(settings.ollama_origin + "/api/version", timeout=10) as response:
        ollama_version = json.load(response)["version"]
    tag = lambda name: name if ":" in name else name + ":latest"
    embedding_digest = next(x["digest"] for x in installed_models if x["name"] == tag(models.embedding_model))
    if manifest.get("model_digest") and embedding_digest != manifest["model_digest"]:
        raise RuntimeError(f"Snapshot expects embedding digest {manifest['model_digest']}; Ollama reports {embedding_digest}")
    report = {"ollama_version": ollama_version, "model_id": models.model_id,
              "model_digest": next(x["digest"] for x in installed_models if x["name"] == tag(models.model_id)),
              "embedding_model": models.embedding_model,
              "embedding_digest": embedding_digest,
              "qdrant_path": str(args.qdrant.resolve()), "collection": args.collection,
              "snapshot_manifest": str(manifest_path.resolve()) if manifest else None,
              "embedding_revision": settings.embedding_revision,
              "preprocessing_revision": manifest.get("preprocessing_revision"),
              "snapshot_chunks": None,
              "corpus_sha256": hashlib.sha256(Path("data/legal_corpus/chunks.jsonl").read_bytes()).hexdigest(),
              "checks": []}
    with TestClient(create_app(settings, models=models), base_url=BASE) as client:
        for name, question, state, domain, layer, expected_state in CASES:
            row = {"name": name, "route": None, "selected": [], "low_confidence": None}
            try:
                row["route"] = models.route((("user", question),))
            except Exception as error:
                row["route_error"] = f"{type(error).__name__}: {error}"
            try:
                result = models.search_index().search(question, state, domain)
                report["snapshot_chunks"] = result.coverage["indexed_chunks"]
                row.update({"selected": [{"state": x["state"], "layer": x["layer"], "citation": x["citation"]}
                                         for x in result.chunks],
                            "low_confidence": result.low_confidence})
                if layer:
                    found = any(x.get("layer") == layer and x.get("state") == expected_state for x in result.chunks)
                    row["retrieval_status"] = "passed" if found and not result.low_confidence else "failed"
                    if not found or result.low_confidence:
                        row["retrieval_error"] = "Expected jurisdiction/layer evidence was not confidently selected."
                elif name == "no_coverage_refusal":
                    row["retrieval_status"] = "passed" if result.low_confidence else "failed"
                    if not result.low_confidence:
                        row["retrieval_error"] = "No-coverage query did not become low confidence."
            except Exception as error:
                row["retrieval_status"] = "error"
                row["retrieval_error"] = f"{type(error).__name__}: {error}"
            response = client.post("/api/guest/messages", headers={"Origin": BASE}, json={"question": question, "state": state})
            if response.status_code != 200:
                row.update({"api_status": response.status_code, "generation_status": "api_failure",
                            "error": {"http_status": response.status_code, "body": response.text[:1000]}})
                report["checks"].append(row)
                continue
            events = {}
            event_name = None
            for line in response.text.splitlines():
                if line.startswith("event: "):
                    event_name = line[7:]
                elif line.startswith("data: ") and event_name:
                    events[event_name] = json.loads(line[6:])
            if "error" in events:
                row.update({"api_status": response.status_code, "generation_status": "api_failure",
                            "error": events["error"]})
                report["checks"].append(row)
                continue
            if "done" not in events:
                row.update({"api_status": response.status_code, "generation_status": "api_failure",
                            "error": {"message": "The streaming API returned no final done event", "events": list(events)}})
                report["checks"].append(row)
                continue
            reply = events["done"]["reply"]
            row.update({"api_status": response.status_code, "reply": reply,
                        "generation_status": "refused_insufficient_coverage" if name == "no_coverage_refusal" else
                        "evidence_only_fallback" if "Verified source excerpts only" in reply else "answered"})
            if row["generation_status"] == "evidence_only_fallback":
                if not ("[Source 1]" in reply and "https://" in reply and "Verbatim excerpt:" in reply):
                    row["generation_status"] = "invalid_evidence_fallback"
                    row["generation_error"] = "Fallback omitted its source ID, URL, or verbatim excerpt."
            if name == "no_coverage_refusal" and "Limited material available" not in reply:
                row["generation_status"] = "unexpected_generation"
                row["generation_error"] = "Expected an insufficient-coverage refusal."
            report["checks"].append(row)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    passed = sum(1 for row in report["checks"] if row.get("generation_status") not in {
        "api_failure", "invalid_evidence_fallback", "unexpected_generation"
    } and row.get("retrieval_status") not in {"failed", "error"} and not row.get("route_error"))
    print(json.dumps({"output": str(args.output), "passed": passed, "total": len(report["checks"]),
                      "collection": args.collection}))
    if passed != len(report["checks"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
