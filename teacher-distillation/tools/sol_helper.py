"""Collect Sol rewrites from the team's Hugging Face dataset and export student conversations."""
import argparse
import datetime as dt
import json
import re
import sqlite3
import sys
import tempfile
from contextlib import ExitStack, closing
from pathlib import Path

from huggingface_hub import CommitOperationAdd, HfApi, hf_hub_download
from huggingface_hub.errors import RepositoryNotFoundError
from huggingface_hub.errors import HfHubHTTPError

HERE = Path(__file__).resolve().parent
ASTRA_TOOLS = HERE if (HERE / "teacher_helper.py").is_file() else HERE.parents[1] / "scripts" / "teacher_queue"
sys.path.insert(0, str(ASTRA_TOOLS))

from astra_queues import DOMAINS, prepare_queues, queue_stamp, source_versions
from teacher_helper import Session, NEED_CHAT, CASE_READY, WAIT_REPLY, dumps, effective, in_ranges, local_date, merge_from, parse_records, read_prompt, sha256, task_paths


TEAM = json.loads((ASTRA_TOOLS / "team.json").read_text(encoding="utf-8"))
RANGES = json.loads((ASTRA_TOOLS / "assignments.json").read_text(encoding="utf-8"))["family"]
VERSION, PROMPT = read_prompt(HERE / "sol_prompt.txt")
MODEL = "GPT-6.2 Sol"
SPLITS = ("train", "validation", "test")
SOL_REPO = "Law-based-slms/sol-distilltion"


class Snapshot:
    def __init__(self, api, local_only=False):
        self.repo = TEAM["repo"]
        info = api.dataset_info(self.repo, files_metadata=True)
        self.revision = info.sha
        self.blobs = {f.rfilename: f.blob_id for f in info.siblings}
        try:
            dest = None if local_only else api.dataset_info(SOL_REPO, files_metadata=True)
        except RepositoryNotFoundError:
            dest = None
        if dest and dest.private is not True:
            raise ValueError(f"Sol's destination {SOL_REPO} must be a private dataset.")
        self.sol_revision = dest.sha if dest else None
        self.export_version = f"{self.revision[:12]}-{(self.sol_revision or 'local')[:12]}"
        self.files = {p for p in self.blobs if not p.startswith("sol/")}
        if dest:
            self.files.update(f.rfilename for f in dest.siblings if f.rfilename.startswith("sol/"))

    def records(self, path):
        private = path.startswith("sol/")
        cached = hf_hub_download(SOL_REPO if private else self.repo, path, repo_type="dataset",
                                 revision=self.sol_revision if private else self.revision)
        with open(cached, encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    yield json.loads(line)


def request_key(case, trace):
    identity = [case["doc_id"], case["domain"], case.get("source_text_sha256", case["text_sha256"]),
                trace.get("source_response_sha256", trace["response_sha256"]),
                MODEL, VERSION, sha256(PROMPT)]
    return sha256(dumps(identity))[:24]


def combined_records(snapshot, domain, work):
    stamp = queue_stamp(source_versions(snapshot), TEAM["model"])
    path = f"sol/queues/{stamp}/{domain}.jsonl"
    if path in snapshot.files:
        yield from snapshot.records(path)
        return
    root = prepare_queues(snapshot, work, TEAM["model"])
    with (root / f"{domain}.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def combined_pairs(snapshot, domain, work):
    for record in combined_records(snapshot, domain, work):
        case, trace = record["case"], record["astra"]
        if (case["doc_id"] != trace["doc_id"] or case["domain"] != domain or trace["domain"] != domain
                or trace["model"] != TEAM["model"] or trace["status"] != "ok"
                or sha256(case["text"]) != case["text_sha256"] or sha256(trace["response"]) != trace["response_sha256"]):
            raise ValueError(f"Invalid combined {domain} queue record for {case['doc_id']}")
        yield request_key(case, trace), case, trace


def pairs(snapshot, member, domain):
    paths = task_paths(TEAM, member, domain)
    if paths["output"] not in snapshot.files:
        return
    traces = effective(list(snapshot.records(paths["output"])))
    eligible = {k: r for k, r in traces.items() if r["status"] == "ok"
                and r["model"] == TEAM["model"] and r["domain"] == domain
                and (domain != "family" or in_ranges(r["rank"], RANGES[member]))}
    spec = re.escape(paths["queue"]).replace(re.escape("{n}"), r"([0-9]+)")
    for path in sorted(p for p in snapshot.files if re.fullmatch(spec, p)):
        if not eligible:
            break
        for case in snapshot.records(path):
            trace = eligible.pop(case["doc_id"], None)
            if trace is None:
                continue
            if (case["rank"] != trace["rank"] or case["domain"] != domain
                    or not case["text"].strip() or sha256(case["text"]) != case["text_sha256"]
                    or not trace["response"].strip() or sha256(trace["response"]) != trace["response_sha256"]):
                raise ValueError(f"Queue/Astra source mismatch for {case['doc_id']}")
            yield request_key(case, trace), case, trace
    if eligible:
        raise ValueError(f"{len(eligible)} usable Astra records missing from {paths['queue']}")


def validate(reply, key):
    fields = {"request_id", "full_case", "general", "what_if", "clarification"}
    if not isinstance(reply, dict) or set(reply) != fields or reply["request_id"] != key:
        raise ValueError("Expected the four fields and the request_id for this case.")

    def text(value):
        return isinstance(value, str) and bool(value.strip()) and all(
            tag not in value for tag in ("<think>", "</think>"))

    if reply["full_case"] is not None and not text(reply["full_case"]):
        raise ValueError("full_case must be a nonempty string or null")
    for name in ("general", "what_if"):
        obj = reply[name]
        if obj is not None and (not isinstance(obj, dict) or set(obj) != {"question", "basis", "answer"}
                                or not all(map(text, obj.values()))):
            raise ValueError(f"Invalid {name} question, basis, or answer")
    obj = reply["clarification"]
    if obj is not None:
        if not isinstance(obj, dict) or set(obj) != {"scenario", "missing_facts", "questions"} or not text(obj["scenario"]):
            raise ValueError("Invalid clarification scenario")
        for field, lo, hi in (("missing_facts", 1, 2), ("questions", 2, 3)):
            items = obj[field]
            if not isinstance(items, list) or not lo <= len(items) <= hi or not all(map(text, items)):
                raise ValueError(f"Expected {lo} to {hi} strings in {field}")


def ledger_path(member, domain):
    return f"sol/outputs/{domain}/{member or 'combined'}.jsonl"


def accepted(snapshot, path):
    if path not in snapshot.files:
        return {}
    records = {}
    for record in snapshot.records(path):
        key = record["reply"]["request_id"]
        validate(record["reply"], key)
        if key in records:
            raise ValueError(f"Duplicate request_id in {path}")
        records[key] = record
    return records


def sync(api, path, db):
    pending = dict(db.execute("SELECT id, record FROM pending"))
    if not pending:
        return
    head = Snapshot(api)
    require_destination(head)
    records = accepted(head, path)
    def completed():
        return sum(r.get("status", "ok") == "ok" for r in records.values())

    previous = completed()
    added = False
    conflicts = []
    for key, raw in pending.items():
        record = json.loads(raw)
        if record["reply"].get("request_id") != key:
            conflicts.append((key, raw))
            print(f"Case {record.get('doc_id')}: saved reply ID differs from its pending ID; retained for review.")
            continue
        validate(record["reply"], key)
        if key in records:
            if record.get("status") == "bad" and records[key]["reply"] == record["reply"]:
                records[key] = record
                added = True
            elif records[key].get("status") == "bad":
                records[key] = record
                added = True
            elif records[key]["reply"] != record["reply"]:
                conflicts.append((key, raw))
        else:
            records[key] = record
            added = True
    if added:
        data = "".join(dumps(record) for record in records.values()).encode()
        total = completed()
        ledger = Path(path)
        message = f"{ledger.stem} ({ledger.parent.name}): {total} records ({total - previous:+d})"
        api.upload_file(path_or_fileobj=data, path_in_repo=path, repo_id=SOL_REPO, repo_type="dataset",
                        parent_commit=head.sol_revision, commit_message=message)
        remote = accepted(Snapshot(api), path)
        if any(remote.get(key) != record for key, record in records.items()):
            raise OSError("Remote verification failed; local replies are still pending.")
    with db:
        if conflicts:
            db.execute("CREATE TABLE IF NOT EXISTS conflicts (id TEXT, record TEXT, PRIMARY KEY (id, record))")
            db.executemany("INSERT OR IGNORE INTO conflicts VALUES (?, ?)", conflicts)
            print(f"Kept {len(conflicts)} alternate replies in the local conflicts table. The Hub replies take precedence.")
        db.executemany("DELETE FROM pending WHERE id = ? AND record = ?", pending.items())
    print(f"Synced {len(pending) - len(conflicts)} locally saved replies to {path}.")


def domain_replies(snapshot, domain, work, include_local=True):
    result = {}
    prefix = f"sol/outputs/{domain}/"
    for path in sorted(p for p in snapshot.files if p.startswith(prefix) and p.endswith(".jsonl")):
        for key, record in accepted(snapshot, path).items():
            result.setdefault(key, record)
    if include_local:
        for local in sorted(work.glob(f"*-{domain}.sqlite3")):
            with closing(sqlite3.connect(local)) as db:
                for key, raw in db.execute("SELECT id, record FROM pending"):
                    record = json.loads(raw)
                    if record["reply"].get("request_id") != key:
                        continue
                    if record.get("status") == "bad" or result.get(key, {}).get("status") == "bad":
                        result[key] = record
                    else:
                        result.setdefault(key, record)
    return {key: r for key, r in result.items() if r.get("status") != "bad"}


class SolSession(Session):
    """Use Astra's terminal state machine with Sol's case packets, validator and ledger."""

    def __init__(self, api, snapshot, member, domain, work, db, upload, chat_every, upload_every):
        import pyperclip
        self.api, self.snapshot, self.db, self.online = api, snapshot, db, upload
        self.name, self.task, self.root = member or "Combined", domain, work
        self.copy, self.paste, self.ask, self.say = pyperclip.copy, pyperclip.paste, input, print
        self.remote_path = ledger_path(member, domain)
        self.spec = task_paths(TEAM, member, domain)["queue"] if member else f"{domain}.jsonl"
        self.expected_model = MODEL
        self.chat_every, self.upload_every = chat_every, upload_every
        self.prompt_path = HERE / "sol_prompt.txt"
        self.prompt_version = VERSION
        self.prompt_body = PROMPT + "\n\nReply to this setup message only with READY. Apply the JSON format to subsequent case messages."
        self.out_path = work / f"{member or 'combined'}-{domain}.jsonl"
        self._repair_tail()
        self.hub = self
        self.ranges = RANGES.get(member) if member and domain == "family" else None
        self.others, self.taken, self.deferred = [], set(), set()
        source = pairs(snapshot, member, domain) if member else combined_pairs(snapshot, domain, work)
        self.entries = {c["doc_id"]: (key, c, t) for key, c, t in source}
        self.queue = [c for _, c, _ in self.entries.values()]
        self.records = []
        self.eff = {}
        done = domain_replies(snapshot, domain, work)
        journal = parse_records(self.out_path.read_bytes(), str(self.out_path)) if self.out_path.exists() else []
        if not upload:
            for r in journal:
                k = r["reply"]["request_id"]
                if r.get("status") == "bad":
                    done.pop(k, None)
                else:
                    done[k] = r
        skips = dict.fromkeys(row[0] for row in db.execute("SELECT id FROM excluded"))
        for key, case, _ in self.entries.values():
            if key in done:
                r = dict(done[key])
                r.setdefault("status", "ok")
                r.setdefault("response", dumps(r["reply"]))
                r.setdefault("response_sha256", sha256(r["response"]))
                r.setdefault("chat_index", 0)
                self.eff[case["doc_id"]] = r
                if r.get("annotator") == self.name:
                    self.records.append(r)
            elif key in skips:
                self.eff[case["doc_id"]] = {"status": "skipped"}
        self.records.sort(key=lambda r: r.get("timestamp_utc", ""))
        self.bad_keys = {(r["doc_id"], r["response_sha256"]) for r in journal if r["status"] == "bad"}
        self.current = self.model = self.chat_index = None
        self.state, self.case_clip = NEED_CHAT, ""
        self.pos = self.drift = self.since_upload = 0

    def load(self):
        return self.queue

    def download(self, path):
        if self.online:
            return Path(hf_hub_download(SOL_REPO, "tools/sol_prompt.txt", repo_type="dataset",
                                        revision=self.snapshot.sol_revision)).read_bytes()
        return None

    def counts(self):
        today = sum(1 for r in self.eff.values() if r.get("timestamp_utc") and r["status"] == "ok"
                    and local_date(r["timestamp_utc"]) == dt.date.today())
        return len(self.eff), len(self.queue) - len(self.eff), today

    def copy_case(self):
        key, c, trace = self.entries[self.current["doc_id"]]
        self.case_clip = dumps({"request_id": key, "doc_id": c["doc_id"], "opinion": c["text"],
                                "astra_summary": trace["response"]})
        self.copy(self.case_clip)
        self.state = WAIT_REPLY
        self.say(f"Copied case rank {c['rank']}: {c['doc_id']} | {c.get('jurisdiction')} | {c.get('year')} | "
                 f"{len(c['text']):,} chars. Paste it into ChatGPT, copy the reply, then press Enter.")

    def save(self, rec):
        key, c, trace = self.entries[rec["doc_id"]]
        if rec["status"] == "skipped":
            rec["reply"] = dict.fromkeys(("general", "full_case", "what_if", "clarification"))
            rec["reply"]["request_id"] = key
        rec.update(source_revision=self.snapshot.revision, text_sha256=c["text_sha256"],
                   astra_sha256=trace["response_sha256"])
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO pending VALUES (?, ?)", (key, dumps(rec)))
        super().save(rec)

    def upload(self):
        if self.online:
            try:
                sync(self.api, self.remote_path, self.db)
            except Exception as error:
                self.say(f"WARNING: upload failed ({error}). Saved locally; press u to retry.")
                return False
        self.since_upload = 0
        return True

    def take_reply(self):
        text = self.paste().strip()
        try:
            reply = json.loads(text)
            validate(reply, self.entries[self.current["doc_id"]][0])
            if (self.current["doc_id"], sha256(text)) in self.bad_keys:
                raise ValueError("identical to a reply marked bad")
        except ValueError as error:
            self.say(f"Not saved: {error}.")
            self.drift += 1
            if self.drift >= 3:
                self.state = NEED_CHAT
                self.say("3 replies in a row had format problems. Start a new chat NOW: p, paste, wait for READY, n.")
            return
        self.pos += 1
        self.drift = 0
        rec = self.record(self.current, "ok", text, [], self.pos)
        self.save(dict(rec, reply=reply))
        _, left, today = self.counts()
        self.say(f"Saved ok ({len(text.split())} words). {today} today, {left:,} remaining.")
        self.current, self.state = self.next_case(), CASE_READY
        if self.since_upload >= self.upload_every:
            self.upload()
        if self.pos >= self.chat_every:
            self.state = NEED_CHAT
            self.say(f"{self.pos} cases in this chat. Start a new chat: p, paste the prompt, wait for READY, then n.")
        elif self.current is not None:
            self.say("Press Enter for the next case.")


def collect(api, member, domain, work, upload=True, chat_every=20, upload_every=25):
    work.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(work / f"{member or 'combined'}-{domain}.sqlite3")) as db:
        db.execute("CREATE TABLE IF NOT EXISTS pending (id TEXT PRIMARY KEY, record TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS excluded (id TEXT PRIMARY KEY)")
        snapshot = Snapshot(api, local_only=not upload)
        if upload:
            require_destination(snapshot)
            sync(api, ledger_path(member, domain), db)
            snapshot = Snapshot(api)
        session = SolSession(api, snapshot, member, domain, work, db, upload, chat_every, upload_every)
        session.start()
        if session.block_finished():
            return
        try:
            while session.handle(input("> ")):
                pass
        except (EOFError, KeyboardInterrupt):
            print("\nQuitting: uploading first.")
            session.upload()
            session.backup()


def messages(case, trace, reply):
    def turn(role, content):
        return {"role": role, "content": content}

    def answer(basis, final):
        return turn("assistant", f"<think>\n{basis}\n</think>\n{final}")

    system = turn("system", f"Explain {case['domain']} law in plain English. Ground legal claims in the available sources. Ask for missing facts when needed.")
    if reply["full_case"]:
        question = turn("user", "Explain what the court decided and why.\n\n" + case["text"])
        yield [system, question, answer(trace["response"], reply["full_case"])]
        follow = reply["what_if"]
        if follow:
            yield [system, question, turn("assistant", reply["full_case"]),
                   turn("user", follow["question"]), answer(follow["basis"], follow["answer"])]
    general = reply["general"]
    if general:
        yield [system, turn("user", general["question"]), answer(general["basis"], general["answer"])]
    clarify = reply["clarification"]
    if clarify:
        yield [system, turn("user", clarify["scenario"]),
               answer("Missing facts: " + "; ".join(clarify["missing_facts"]), "\n".join(clarify["questions"]))]


def split(doc_id):
    bucket = int(sha256(doc_id)[:8], 16) % 100
    return "train" if bucket < 80 else "validation" if bucket < 90 else "test"


def export(api, snapshot, domain, work, upload):
    if upload:
        require_destination(snapshot)
    destination = work / "sft" / snapshot.export_version / domain
    destination.mkdir(parents=True, exist_ok=True)
    counts = dict.fromkeys(SPLITS, 0)
    with tempfile.TemporaryDirectory(dir=destination) as tmp:
        with ExitStack() as stack:
            streams = {s: stack.enter_context((Path(tmp) / f"{s}.jsonl").open("w", encoding="utf-8", newline="\n"))
                       for s in SPLITS}
            records = domain_replies(snapshot, domain, work, include_local=not upload)
            if records:
                for key, case, trace in combined_pairs(snapshot, domain, work):
                    if key not in records:
                        continue
                    s = split(case["doc_id"])
                    for turns in messages(case, trace, records[key]["reply"]):
                        streams[s].write(dumps({"messages": turns}))
                        counts[s] += 1
        for s in SPLITS:
            (Path(tmp) / f"{s}.jsonl").replace(destination / f"{s}.jsonl")
    print(f"{domain} SFT rows {counts} in {destination}")
    if upload:
        ops = [CommitOperationAdd(path_in_repo=f"sol/sft/{snapshot.export_version}/{domain}/{s}.jsonl",
                                  path_or_fileobj=destination / f"{s}.jsonl") for s in SPLITS]
        api.create_commit(repo_id=SOL_REPO, repo_type="dataset", operations=ops, parent_commit=snapshot.sol_revision,
                          commit_message=f"Export {domain} SFT from {snapshot.revision[:12]}")


def require_destination(snapshot):
    if not snapshot.sol_revision:
        raise ValueError(f"Cannot access private dataset {SOL_REPO}. Create it and grant this login write access.")


def publish_queues(api, snapshot, directory):
    require_destination(snapshot)
    prefix = f"sol/queues/{directory.name}"
    operations = [CommitOperationAdd(path_in_repo=f"{prefix}/{d}.jsonl", path_or_fileobj=directory / f"{d}.jsonl")
                  for d in DOMAINS]
    operations.append(CommitOperationAdd(path_in_repo=f"sol/audits/{directory.name}.json",
                                         path_or_fileobj=directory / "audit.json"))
    for name in ("sol_helper.py", "astra_queues.py", "sol_prompt.txt", "SOL_WORKFLOW.md",
                 "teacher_helper.py", "team.json", "assignments.json"):
        operations.append(CommitOperationAdd(path_in_repo=f"tools/{name}", path_or_fileobj=(HERE if (HERE / name).is_file() else ASTRA_TOOLS) / name))
    card = ["---", "configs:"]
    for d in DOMAINS:
        card.extend([f"- config_name: {d}", "  data_files:", "  - split: train", f"    path: {prefix}/{d}.jsonl"])
    card += ["---", "# Sol distillation", "",
             f"Cleaned court opinions and Astra reasoning from `{snapshot.repo}`.",
             "The two dataset configurations are input queues for Sol generation. Student SFT splits are exported separately.",
             "", "See the [Sol workflow](tools/SOL_WORKFLOW.md) for collection, resume, and export commands.",
             f"See the [cleaning audit](sol/audits/{directory.name}.json) for source revisions and exclusions."]
    operations.append(CommitOperationAdd(path_in_repo="README.md", path_or_fileobj=("\n".join(card) + "\n").encode()))
    return api.create_commit(repo_id=SOL_REPO, repo_type="dataset", operations=operations,
                             parent_commit=snapshot.sol_revision, commit_message="Prepare cleaned family and criminal Sol queues")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0].startswith("--") and argv[0] != "--help":
        argv.insert(0, "collect")
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    prepare = actions.add_parser("prepare", help="build both cleaned Astra queues")
    prepare.add_argument("--upload", action="store_true", help="publish queues and collection tools to the private Sol dataset")
    for command in ("status", "collect", "export"):
        p = actions.add_parser(command)
        p.add_argument("--task", required=command != "collect", choices=["family", "criminal"])
        if command == "export":
            p.add_argument("--upload", action="store_true", help="also publish this export to the team dataset")
        else:
            p.add_argument("--me", choices=TEAM["members"], help="use the original member assignment")
            if command == "collect":
                p.add_argument("--root", type=Path, default=HERE.parent)
                p.add_argument("--queue")
                p.add_argument("--merge-from", type=Path)
                p.add_argument("--chat-every", type=int, default=20)
                p.add_argument("--upload-every", type=int, default=25)
                sync_mode = p.add_mutually_exclusive_group()
                sync_mode.add_argument("--upload", dest="upload", action="store_true", default=True,
                                       help="sync replies to Hugging Face (default)")
                sync_mode.add_argument("--local-only", dest="upload", action="store_false",
                                       help="save replies locally for later sync")
    args = parser.parse_args(argv)
    api = HfApi()
    work = HERE.parent / "sol-work"
    if args.action == "collect":
        if not args.task and not args.me:
            parser.error("provide --task or --me")
        args.task = args.task or TEAM["members"][args.me]["domain"]
        work = args.root / "sol-work"
        spec = task_paths(TEAM, args.me, args.task)["queue"] if args.me else f"{args.task}.jsonl"
        if args.queue and not any(re.fullmatch(re.escape(s).replace(re.escape("{n}"), r"\d+"), args.queue)
                                  for s in (spec, Path(spec).name)):
            parser.error(f"--queue must match {spec}")
        if args.merge_from:
            work.mkdir(parents=True, exist_ok=True)
            stem = f"{args.me or 'combined'}-{args.task}"
            rows = [json.loads(line) for line in args.merge_from.read_text(encoding="utf-8").splitlines() if line.strip()]
            for r in rows:
                validate(r["reply"], r["reply"]["request_id"])
                if r["domain"] != args.task or r["annotator"] != (args.me or "Combined"):
                    parser.error("merge file belongs to another task or collector")
            journal = work / f"{stem}.jsonl"
            merge_from(journal, args.merge_from)
            with closing(sqlite3.connect(work / f"{stem}.sqlite3")) as db, db:
                db.execute("CREATE TABLE IF NOT EXISTS pending (id TEXT PRIMARY KEY, record TEXT NOT NULL)")
                latest = {r["reply"]["request_id"]: r for r in parse_records(journal.read_bytes())}
                for k in {r["reply"]["request_id"] for r in rows}:
                    db.execute("INSERT OR IGNORE INTO pending VALUES (?, ?)", (k, dumps(latest[k])))
            return
        if args.chat_every < 1 or args.upload_every < 1:
            parser.error("--chat-every and --upload-every must be positive")
        collect(api, args.me, args.task, work, upload=args.upload, chat_every=args.chat_every,
                upload_every=args.upload_every)
        return
    snapshot = Snapshot(api)
    if args.action == "prepare":
        directory = prepare_queues(snapshot, work, TEAM["model"])
        audit = json.loads((directory / "audit.json").read_text(encoding="utf-8"))
        print(directory, audit["counts"])
        if args.upload:
            print(publish_queues(api, snapshot, directory).commit_url)
    elif args.action == "export":
        export(api, snapshot, args.task, work, args.upload)
    else:
        done = domain_replies(snapshot, args.task, work)
        source = pairs(snapshot, args.me, args.task) if args.me else combined_pairs(snapshot, args.task, work)
        keys = [key for key, _, _ in source]
        print(f"{len(keys)} usable Astra cases, {sum(k in done for k in keys)} with current Sol replies "
              f"available. Source {snapshot.revision}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("Session interrupted.")
    except (OSError, ValueError, sqlite3.Error) as exc:
        sys.exit(str(exc))
