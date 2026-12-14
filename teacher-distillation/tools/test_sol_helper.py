"""Offline tests for case binding, resume, safe Hub writes, and training rows."""
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock, patch

import sol_helper as sol


class Dataset(dict):
    repo = "test/local"
    revision = "fixture-revision"
    sol_revision = "fixture-private-head"

    @property
    def export_version(self):
        return self.revision + "-" + self.sol_revision

    @property
    def files(self):
        return self.keys()

    def records(self, path):
        return iter(self[path])


def fixture():
    case = {"doc_id": "test:1", "domain": "family", "rank": 2001, "text": "Fictional court opinion."}
    case["text_sha256"] = sol.sha256(case["text"])
    trace = {**case, "model": sol.TEAM["model"], "status": "ok", "response": "The court applied its rule."}
    trace["response_sha256"] = sol.sha256(trace["response"])
    snapshot = Dataset({"queues/family_ibrahim.jsonl": [case], "outputs/ibrahim_family.jsonl": [trace]})
    key, _, _ = next(sol.pairs(snapshot, "ibrahim", "family"))
    qa = {"question": "When does the rule apply?", "basis": "The rule requires notice.", "answer": "After notice."}
    reply = {"request_id": key, "full_case": "The court found notice.", "general": qa,
             "what_if": {**qa, "question": "What if there was no notice?"},
             "clarification": {"scenario": "I received a letter.", "missing_facts": ["Delivery date"],
                               "questions": ["When did it arrive?", "Is the date recorded?"]}}
    return snapshot, case, trace, reply


class SolPipelineTest(unittest.TestCase):
    def test_only_private_destination_receives_publication(self):
        api = Mock()
        source = Mock(sha="source-sha", siblings=[])
        api.dataset_info.side_effect = [source, Mock(private=False)]
        with self.assertRaisesRegex(ValueError, "must be a private dataset"):
            sol.Snapshot(api)
        api.create_commit.assert_not_called()
        snap, _, _, _ = fixture()
        with tempfile.TemporaryDirectory() as temp:
            path = sol.prepare_queues(snap, Path(temp), sol.TEAM["model"])
            sol.publish_queues(api, snap, path)
            call = api.create_commit.call_args.kwargs
            self.assertEqual((call["repo_id"], call["parent_commit"]), (sol.SOL_REPO, snap.sol_revision))
            self.assertEqual({op.path_in_repo for op in call["operations"] if op.path_in_repo.endswith(".jsonl")},
                             {f"sol/queues/{path.name}/criminal.jsonl", f"sol/queues/{path.name}/family.jsonl"})
            snap.sol_revision = None
            with self.assertRaisesRegex(ValueError, "Cannot access private dataset"):
                sol.publish_queues(api, snap, path)

    def test_combined_cleaning_and_audit(self):
        snap, case, trace, _ = fixture()
        inputs = snap["queues/family_ibrahim.jsonl"]
        logs = snap["outputs/ibrahim_family.jsonl"]

        def add(doc, text, response, domain="family", model=sol.TEAM["model"]):
            inputs.append(dict(case, doc_id=doc, text=text, text_sha256=sol.sha256(text), domain=domain))
            logs.append(dict(trace, doc_id=doc, response=response, response_sha256=sol.sha256(response),
                             domain=domain, model=model))

        add("test:2", " Fictional  court opinion.\r\n", "A different supported summary.")
        add("test:3", "An unrelated opinion.", "Copied twice.")
        add("test:4", "A separate criminal case.", "Copied twice.", "criminal")
        add("test:5", "Other jurisdiction.", "Wrong teacher.", model="y")
        add("test:6", "Mixed matter.", "One summary.")
        add("test:7", "Mixed matter.", "Another summary.", "criminal")
        add("test:8", " Clean me.\r\n", " A clean summary.\r\n", "criminal")
        add("test:9", "Standalone text.", "Incorrect checksum.")
        logs[-1]["response_sha256"] = "wrong"
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            directory = sol.prepare_queues(snap, work, sol.TEAM["model"])
            self.assertEqual([c["doc_id"] for _, c, _ in sol.combined_pairs(snap, "family", work)], ["test:1"])
            [(_, c, t)] = sol.combined_pairs(snap, "criminal", work)
            self.assertEqual((c["text"], t["response"]), ("Clean me.", "A clean summary."))
            self.assertEqual(c["source_text_sha256"], sol.sha256(" Clean me.\r\n"))
            audit = json.loads((directory / "audit.json").read_text(encoding="utf8"))
            self.assertEqual({k:v for k,v in audit["counts"].items() if k in (
                "duplicate_opinion", "same_reasoning_different_opinions", "conflicting_domains",
                "unverified_model", "response_hash_mismatch")},
                {"duplicate_opinion":1, "same_reasoning_different_opinions":2, "conflicting_domains":2,
                 "unverified_model":1, "response_hash_mismatch":1})

    def test_domain_pipeline_local_resume_and_published_queue(self):
        snap, _, _, reply = fixture()
        api = Mock()
        with tempfile.TemporaryDirectory() as temp, patch.object(sol, "Snapshot", return_value=snap):
            work = Path(temp)
            folder = sol.prepare_queues(snap, work, sol.TEAM["model"])
            snap[f"sol/queues/{folder.name}/family.jsonl"] = [
                json.loads(line) for line in (folder / "family.jsonl").read_text(encoding="utf8").splitlines()]
            with patch.object(sol, "prepare_queues", side_effect=AssertionError("use published queue")), \
                    patch.object(sol.SolSession, "download", return_value=None), patch("pyperclip.copy") as copy, patch("pyperclip.paste", return_value=json.dumps(reply)), \
                    patch("builtins.input", side_effect=["y", "p", "n", "", "", "y"]), patch("builtins.print") as say:
                sol.collect(api, None, "family", work, upload=False)
                sol.collect(api, None, "family", work, upload=False)
                sol.export(api, snap, "family", work, False)
            say.assert_any_call("Combined (family): 0 done, 1 remaining, 0 today (queue family.jsonl, 1 cases)")
            self.assertTrue(any("1 today, 0 remaining." in str(c) for c in say.call_args_list))
            say.assert_any_call("Combined (family): 1 done, 0 remaining, 1 today (queue family.jsonl, 1 cases)")
            self.assertEqual(copy.call_count, 2)
            self.assertFalse(api.mock_calls)
            self.assertEqual(sum(len(p.read_text(encoding="utf8").splitlines())
                                 for p in (work / "sft" / snap.export_version / "family").glob("*.jsonl")), 4)

    def test_collect_sync_export_resume(self):
        snap, case, trace, reply = fixture()
        path = sol.ledger_path("ibrahim", "family")
        api = Mock()

        def upload(**args):
            self.assertEqual(args["commit_message"], "ibrahim (family): 1 records (+1)")
            self.assertEqual(args["parent_commit"], snap.sol_revision)
            self.assertEqual(args["repo_id"], sol.SOL_REPO)
            self.assertEqual(args["path_in_repo"], path)
            snap[path] = [json.loads(line) for line in args["path_or_fileobj"].splitlines()]

        api.upload_file.side_effect = upload
        with tempfile.TemporaryDirectory() as temp, patch.object(sol, "Snapshot", return_value=snap):
            work = Path(temp)
            with patch.object(sol.SolSession, "download", return_value=None), patch("pyperclip.copy") as copy, patch("pyperclip.paste", return_value=json.dumps(reply)), \
                    patch("builtins.input", side_effect=["y", "p", "n", "", "", "y"]):
                sol.collect(api, "ibrahim", "family", work)
                sol.collect(api, "ibrahim", "family", work)
            self.assertEqual(copy.call_count, 2)
            packet = json.loads(copy.call_args.args[0])
            self.assertEqual((packet["opinion"], packet["astra_summary"]), (case["text"], trace["response"]))
            api.upload_file.assert_called_once()
            sol.export(api, snap, "family", work, False)
            for s in sol.SPLITS:
                file = work / "sft" / snap.export_version / "family" / f"{s}.jsonl"
                rows = [json.loads(line)["messages"] for line in file.read_text(encoding="utf-8").splitlines()]
                if s != sol.split(case["doc_id"]):
                    self.assertEqual(rows, [])
                    continue
                self.assertEqual([len(x) for x in rows], [3, 5, 3, 3])
                self.assertEqual(rows[0][:2], rows[1][:2])
                self.assertEqual(rows[1][2], {"role": "assistant", "content": reply["full_case"]})
                self.assertIn(trace["response"], rows[0][2]["content"])
                self.assertNotIn(trace["response"], rows[0][1]["content"])
                self.assertTrue(rows[-1][-1]["content"].endswith("\n".join(reply["clarification"]["questions"])))
            snap["outputs/ibrahim_family.jsonl"].append(dict(trace, status="bad"))
            snap.revision = "fixture-with-bad-mark"
            self.assertEqual(list(sol.pairs(snap, "ibrahim", "family")), [])
            sol.export(api, snap, "family", work, True)
            ops = api.create_commit.call_args.kwargs["operations"]
            self.assertEqual({o.path_in_repo for o in ops},
                             {f"sol/sft/{snap.export_version}/family/{s}.jsonl" for s in sol.SPLITS})
            self.assertTrue(all(Path(o.path_or_fileobj).read_bytes() == b"" for o in ops))

    def test_nulls_wrong_case_changed_source_and_parts(self):
        snap, case, trace, reply = fixture()
        with self.assertRaises(ValueError):
            sol.validate(reply, "other-case")
        for field, malformed in (("general", {}), ("clarification", {"scenario": "x"}), ("full_case", [])):
            with self.assertRaises(ValueError):
                sol.validate({**reply, field: malformed}, reply["request_id"])
        sol.validate({**reply, "full_case": None}, reply["request_id"])
        self.assertEqual(len(list(sol.messages(case, trace, {**reply, "full_case": None}))), 2)
        trace["response"] = "Corrected explanation."
        trace["response_sha256"] = sol.sha256(trace["response"])
        self.assertNotEqual(next(sol.pairs(snap, "ibrahim", "family"))[0], reply["request_id"])
        case["domain"] = trace["domain"] = "criminal"
        criminal = Dataset({"outputs/ibrahim.jsonl": [trace], "queues/criminal_A_part1.jsonl": [],
                            "queues/criminal_A_part2.jsonl": [case]})
        self.assertEqual(len(list(sol.pairs(criminal, "ibrahim", "criminal"))), 1)
        trace["model"] = "other model"
        self.assertEqual(list(sol.pairs(criminal, "ibrahim", "criminal")), [])

    def test_interrupted_upload_keeps_local_reply_and_reconciles_conflict(self):
        snap, _, _, reply = fixture()
        path = sol.ledger_path("ibrahim", "family")
        api = Mock()
        api.upload_file.side_effect = OSError("network unavailable")
        with closing(sqlite3.connect(":memory:")) as db, patch.object(sol, "Snapshot", return_value=snap):
            db.execute("CREATE TABLE pending (id TEXT PRIMARY KEY, record TEXT NOT NULL)")
            db.execute("INSERT INTO pending VALUES (?, ?)", (reply["request_id"], sol.dumps({"reply": reply})))
            db.commit()
            with self.assertRaises(OSError):
                sol.sync(api, path, db)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM pending").fetchone(), (1,))
            snap[path] = [{"reply": {**reply, "full_case": "Another accepted reply."}}]
            sol.sync(api, path, db)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM pending").fetchone(), (0,))
            self.assertEqual(json.loads(db.execute("SELECT record FROM conflicts").fetchone()[0])["reply"], reply)
            api.upload_file.assert_called_once()


if __name__ == "__main__":
    unittest.main()
