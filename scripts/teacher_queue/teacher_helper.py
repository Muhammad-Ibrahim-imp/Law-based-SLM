#!/usr/bin/env python3
"""Teacher-distillation collection helper: copies one case at a time to the clipboard, checks the
ChatGPT reply you copy back, saves it, and uploads your output file to the Hub.

    python teacher_helper.py --me <name> [--task criminal|family] [--chat-every 20] [--upload-every 25]
    python teacher_helper.py --me <name> [--task ...] --merge-from <file>     # after a refused upload

--task defaults to your own domain in team.json. Family work only serves the ranks assigned to you in
assignments.json and skips cases anyone else has already done.

Python 3.10+; needs pyperclip and huggingface_hub. Paths in team.json are relative to --root
(default: the folder above this file, i.e. your local copy of the dataset repo). See HOW_TO_RUN.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SENTINEL = "NO_REASONING_EXTRACTABLE"
MIN_WORDS, MAX_WORDS = 120, 700
DRIFT_RUN = 3

_HEADING = re.compile(r"^\s{0,3}#{1,6}\s", re.M)
_BULLET = re.compile(r"^\s*[-*•+]\s+\S", re.M)
_NUMBER = re.compile(r"^\s*\(?\d{1,2}[.)]\s+\S", re.M)
_EMPHASIS = re.compile(r"\*\*[^*\n]+\*\*|__[^_\n]+__")
_PREAMBLE = re.compile(r"^\s*(here is|here's|here are|sure|certainly|of course|below is|okay|ok\b)", re.I)


def sha256(data: str | bytes) -> str:
    return hashlib.sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


def norm(s: str) -> str:
    return s.replace("\r\n", "\n").replace("\r", "\n").strip()


def squash(s: str) -> str:
    return " ".join(s.split())


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def local_date(ts: str) -> dt.date:
    return dt.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).astimezone().date()


# ---------------------------------------------------------------- files
def read_prompt(path: Path) -> tuple[str, str]:
    """(version, prompt body) from prompt.txt: 'prompt_version: vN', a blank line, then the prompt."""
    text = path.read_text(encoding="utf-8")
    head, sep, body = text.partition("\n\n")
    if not sep or not head.startswith("prompt_version:"):
        raise SystemExit(f"{path} does not start with 'prompt_version: ...' and a blank line")
    return head.split(":", 1)[1].strip(), body.rstrip("\n")


def queue_paths(root: Path, spec: str) -> list[Path]:
    """One file, or part files when the spec holds {n}: part1, part2, ... while they exist locally."""
    if "{n}" not in spec:
        return [root / spec] if (root / spec).exists() else []
    out, n = [], 1
    while (root / spec.format(n=n)).exists():
        out.append(root / spec.format(n=n))
        n += 1
    return out


def task_paths(team: dict, name: str, task: str) -> dict[str, str]:
    """Queue spec, Hub output path and local output file for one person's task."""
    m = team["members"][name]
    if task == m["domain"]:
        return {"queue": m["queue"], "output": m["output"], "local": f"outputs_{name}.jsonl"}
    if task == "family":
        return {"queue": f"queues/family_{name}.jsonl", "output": f"outputs/{name}_family.jsonl",
                "local": f"outputs_{name}_family.jsonl"}
    raise SystemExit(f"{name} has no {task} queue")


def family_outputs(team: dict) -> dict[str, str]:
    """person -> Hub path of their family output file."""
    return {p: task_paths(team, p, "family")["output"] for p in team["members"]}


def in_ranges(rank: int, ranges: list) -> bool:
    return any(lo <= rank <= hi for lo, hi in ranges)


def load_queue(paths: list[Path]) -> list[dict]:
    recs = []
    for p in paths:
        with open(p, encoding="utf-8") as fh:
            recs.extend(json.loads(line) for line in fh if line.strip())
    recs.sort(key=lambda r: r["rank"])
    return recs


def parse_records(data: bytes | str, source: str = "") -> list[dict]:
    """JSONL records; a damaged line (e.g. power loss mid-write) is skipped with a warning."""
    text = data.decode("utf-8") if isinstance(data, bytes) else data
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            print(f"WARNING: skipping damaged line {i} in {source or 'records'}")
    return out


def effective(records: list[dict]) -> dict[str, dict]:
    """Latest record per doc_id that is not 'bad' and not a reply later marked bad."""
    bad = {(r["doc_id"], r["response_sha256"]) for r in records if r["status"] == "bad"}
    out = {}
    for r in records:
        if r["status"] != "bad" and (r["doc_id"], r["response_sha256"]) not in bad:
            out[r["doc_id"]] = r
    return out


def keys(records: list[dict]) -> set[tuple[str, str]]:
    return {(r["doc_id"], r["response_sha256"]) for r in records}


def merge_records(a: list[dict], b: list[dict]) -> list[dict]:
    """Union of two append-only record lists (identical records once), in timestamp order."""
    seen, out = set(), []
    for r in sorted(a + b, key=lambda r: r["timestamp_utc"]):
        k = json.dumps(r, sort_keys=True, ensure_ascii=False)
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def dumps(r: dict) -> str:
    return json.dumps(r, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------- validation
def validate(reply: str, case_clip: str, case_text: str, prompt_body: str,
             bad_keys: set | None = None, doc_id: str = "") -> tuple[str | None, list[str], str | None]:
    """(status, warnings, error). error set -> reject; status 'ok' or 'no_reasoning'."""
    r = norm(reply)
    if not r:
        return None, [], "the clipboard is empty"
    if r == norm(case_clip):
        return None, [], "the clipboard still holds the case: copy ChatGPT's reply first"
    if r == "READY":
        return None, [], "that is the READY reply, not a case reply"
    if r == SENTINEL:
        return "no_reasoning", [], None
    if squash(r) == squash(prompt_body) or squash(prompt_body)[:200] in squash(r):
        return None, [], "that is the extraction prompt, not a reply"
    if len(r) < 20:
        return None, [], f"too short to be a reply: {r!r}"
    if squash(r) in squash(case_text):
        return None, [], "that text is part of the case itself, not ChatGPT's reply"
    if bad_keys and (doc_id, sha256(r)) in bad_keys:
        return None, [], "identical to a reply you marked bad: regenerate it in ChatGPT"
    w = []
    if _HEADING.search(r):
        w.append("markdown heading")
    if _BULLET.search(r):
        w.append("bullet list")
    if _NUMBER.search(r):
        w.append("numbered list")
    if _EMPHASIS.search(r):
        w.append("markdown bold/emphasis")
    if _PREAMBLE.match(r):
        w.append("preamble (e.g. 'Here is', 'Sure')")
    n = len(r.split())
    if not MIN_WORDS <= n <= MAX_WORDS:
        w.append(f"{n} words (expected {MIN_WORDS}-{MAX_WORDS})")
    return "ok", w, None


# ---------------------------------------------------------------- hub
class Hub:
    """The few Hub calls the helper needs (dataset repo)."""

    def __init__(self, repo: str):
        from huggingface_hub import HfApi
        self.api, self.repo = HfApi(), repo

    def download(self, path: str) -> bytes | None:
        """Fresh copy of a repo file, or None if it does not exist. Network errors raise."""
        from huggingface_hub import hf_hub_download
        from huggingface_hub.errors import EntryNotFoundError
        with tempfile.TemporaryDirectory() as d:
            try:
                p = hf_hub_download(self.repo, path, repo_type="dataset", local_dir=d, force_download=True)
            except EntryNotFoundError:
                return None
            return Path(p).read_bytes()

    def upload(self, data: bytes, path: str, message: str) -> None:
        self.api.upload_file(path_or_fileobj=data, path_in_repo=path, repo_id=self.repo,
                             repo_type="dataset", commit_message=message)

    def list_files(self) -> list[str]:
        return self.api.list_repo_files(self.repo, repo_type="dataset")


# ---------------------------------------------------------------- session
NEED_CHAT, CASE_READY, WAIT_REPLY = "need_chat", "case_ready", "wait_reply"


class Session:
    def __init__(self, name: str, team: dict, root: Path, prompt_path: Path, hub, clip_copy, clip_paste,
                 ask=input, say=print, chat_every: int = 20, upload_every: int = 25,
                 task: str | None = None, assignments: dict | None = None):
        if name not in team["members"]:
            raise SystemExit(f"--me must be one of: {', '.join(team['members'])}")
        self.name, self.member, self.root = name, team["members"][name], root
        self.task = task or self.member["domain"]
        paths = task_paths(team, name, self.task)
        self.spec = paths["queue"]
        self.expected_model = team["model"]
        self.hub, self.copy, self.paste, self.ask, self.say = hub, clip_copy, clip_paste, ask, say
        self.chat_every, self.upload_every = chat_every, upload_every
        self.remote_path = paths["output"]
        self.out_path = root / paths["local"]
        self.prompt_path = prompt_path
        self.prompt_version, self.prompt_body = read_prompt(prompt_path)
        self.ranges = None
        self.others: list[str] = []      # other people's family output files on the Hub
        self.taken: set[str] = set()     # doc_ids someone else already did
        if self.task == "family":
            if assignments is None:
                assignments = json.loads((HERE / "assignments.json").read_text(encoding="utf-8"))
            self.ranges = assignments.get("family", {}).get(name)
            if not self.ranges:
                raise SystemExit(f"no family ranks are assigned to {name} in assignments.json: ask Uzair")
            self.others = [o for o in family_outputs(team).values() if o != self.remote_path]
        self.queue = self.load()
        if not self.queue:
            raise SystemExit(f"no queue file found for {self.spec} under {root} "
                             f"(or none of its ranks are assigned to you): download it first")
        self.records = parse_records(self.out_path.read_bytes(), str(self.out_path)) if self.out_path.exists() else []
        self._repair_tail()
        self.eff = effective(self.records)
        self.bad_keys = {(r["doc_id"], r["response_sha256"]) for r in self.records if r["status"] == "bad"}
        self.deferred: set[str] = set()   # marked bad this session: redone next session
        self.model = None
        self.chat_index = None
        self.pos = 0
        self.drift = 0
        self.since_upload = 0
        self.state = NEED_CHAT
        self.current = None
        self.case_clip = ""

    # -- file
    def _repair_tail(self) -> None:
        if self.out_path.exists() and self.out_path.stat().st_size:
            with open(self.out_path, "rb") as fh:
                fh.seek(-1, os.SEEK_END)
                if fh.read(1) != b"\n":
                    with open(self.out_path, "ab") as fa:
                        fa.write(b"\n")

    def save(self, rec: dict) -> None:
        with open(self.out_path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(dumps(rec))
            fh.flush()
            os.fsync(fh.fileno())
        self.records.append(rec)
        if rec["status"] == "bad":
            self.bad_keys.add((rec["doc_id"], rec["response_sha256"]))
            if self.eff.get(rec["doc_id"], {}).get("response_sha256") == rec["response_sha256"]:
                del self.eff[rec["doc_id"]]
        else:
            self.eff[rec["doc_id"]] = rec
            self.since_upload += 1

    def backup(self) -> None:
        if not self.out_path.exists():
            return
        dest = self.root / "backups" / f"{self.out_path.stem}_{dt.date.today().isoformat()}.jsonl"
        if not dest.exists():
            dest.parent.mkdir(exist_ok=True)
            shutil.copy2(self.out_path, dest)

    # -- queue
    def load(self) -> list[dict]:
        q = load_queue(queue_paths(self.root, self.spec))
        return q if self.ranges is None else [r for r in q if in_ranges(r["rank"], self.ranges)]

    def load_taken(self) -> None:
        """doc_ids already done (any non-bad record) in the other people's family output files."""
        for path in self.others:
            try:
                data = self.hub.download(path)
            except Exception as e:  # offline: carry on; ranges are disjoint, so overlaps are rare
                self.say(f"WARNING: could not download {path} to check for cases already done ({type(e).__name__}).")
                continue
            if data:
                self.taken |= set(effective(parse_records(data, path))) - set(self.eff)
        if self.taken:
            n = sum(r["doc_id"] in self.taken for r in self.queue)
            if n:
                self.say(f"{n} of your assigned cases were already done by someone else; they are skipped.")

    def block_finished(self) -> bool:
        """Family only: True (with the message) once no assigned case is left."""
        if self.task != "family" or self.current is not None:
            return False
        extra = " Cases you marked bad are redone in your next session." if self.deferred else ""
        self.say("family block finished, ask Uzair for more." + extra)
        return True

    def next_case(self) -> dict | None:
        for r in self.queue:
            if r["doc_id"] not in self.eff and r["doc_id"] not in self.deferred and r["doc_id"] not in self.taken:
                return r
        more = self.load()   # a new part file downloaded meanwhile?
        if len(more) > len(self.queue):
            self.queue = more
            return self.next_case()
        return None

    def counts(self) -> tuple[int, int, int]:
        done = sum(1 for r in self.queue if r["doc_id"] in self.eff)
        today = sum(1 for r in self.eff.values()
                    if r["status"] in ("ok", "no_reasoning") and local_date(r["timestamp_utc"]) == dt.date.today())
        left = sum(1 for r in self.queue if r["doc_id"] not in self.eff and r["doc_id"] not in self.taken)
        return done, left, today

    def record(self, case: dict, status: str, response: str, warnings: list[str], position) -> dict:
        return {"doc_id": case["doc_id"], "rank": case["rank"], "domain": case["domain"],
                "annotator": self.name, "model": self.model, "prompt_version": self.prompt_version,
                "chat_index": self.chat_index, "position_in_chat": position, "timestamp_utc": now_utc(),
                "status": status, "response": response, "response_sha256": sha256(response), "warnings": warnings}

    # -- start
    def start(self) -> None:
        if self.task == "family":
            self.load_taken()
        done, left, today = self.counts()
        rng = f", ranks {', '.join(f'{lo}-{hi}' for lo, hi in self.ranges)}" if self.ranges else ""
        self.say(f"{self.name} ({self.task}): {done:,} done, {left:,} remaining, {today:,} today "
                 f"(queue {self.spec}{rng}, {len(self.queue):,} cases)")
        a = self.ask(f"Are you using {self.expected_model} in ChatGPT? [y/n] ").strip().lower()
        if a.startswith("y"):
            self.model = self.expected_model
        else:
            self.model = self.ask("Which model are you using? ").strip() or "unknown"
            self.say(f"WARNING: the team uses {self.expected_model}; '{self.model}' is recorded with every reply.")
        self.say(f"Prompt version {self.prompt_version}.")
        try:
            remote = self.hub.download("tools/prompt.txt")
        except Exception as e:  # offline is fine; we check again next time
            self.say(f"Could not reach the Hub to check the prompt version ({type(e).__name__}).")
            remote = None
        if remote is not None:
            rv = remote.decode("utf-8").partition("\n")[0].split(":", 1)[-1].strip()
            if remote != self.prompt_path.read_bytes():
                self.say(f"WARNING: tools/prompt.txt on the Hub ({rv}) differs from yours ({self.prompt_version}). "
                         "Update your tools (HOW_TO_RUN.md step 8) before continuing.")
        self.backup()
        if self.out_path.exists():
            self.chat_index = max((r["chat_index"] or 0 for r in self.records), default=0)
        self.current = self.next_case()
        self.say("Start a NEW chat in ChatGPT, press p (copies the prompt), paste it, wait for READY, then press n.")

    # -- commands
    def handle(self, cmd: str) -> bool:
        """One command; returns False to quit."""
        cmd = cmd.strip().lower()
        fn = {"": self.enter, "p": self.cmd_prompt, "n": self.cmd_new_chat, "s": self.cmd_skip,
              "b": self.cmd_bad, "r": self.cmd_recopy, "u": self.cmd_upload, "q": None}.get(cmd, "?")
        if fn is None:
            self.upload()
            self.backup()
            return False
        if fn == "?":
            self.say("Commands: Enter next step | p prompt | n new chat | s skip | b mark last bad | "
                     "r re-copy case | u upload | q quit")
            return True
        fn()
        if self.block_finished():
            self.upload()
            self.backup()
            return False
        return True

    def enter(self) -> None:
        if self.current is None:
            self.say("Queue finished. If there is a next part file on the Hub, download it into queues/ "
                     "and press Enter.")
            self.current = self.next_case()
            return
        if self.state == NEED_CHAT:
            self.say("First start a new chat: p, paste the prompt into ChatGPT, wait for READY, then press n.")
        elif self.state == CASE_READY:
            self.copy_case()
        else:
            self.take_reply()

    def copy_case(self) -> None:
        c = self.current
        self.copy(f"Case ID: {c['doc_id']}\n\n{c['text']}")
        self.case_clip = self.paste()
        self.state = WAIT_REPLY
        self.say(f"Copied case rank {c['rank']}: {c['doc_id']} | {c['jurisdiction']} | {c['year']} | "
                 f"{c['chars']:,} chars. Paste it into ChatGPT, copy the reply, then press Enter.")

    def take_reply(self) -> None:
        reply = self.paste()
        status, warns, err = validate(reply, self.case_clip, self.current["text"], self.prompt_body,
                                      self.bad_keys, self.current["doc_id"])
        if err:
            self.say(f"Not saved: {err}.")
            return
        text = norm(reply)
        if warns:
            self.say("Format warnings: " + "; ".join(warns))
            self.say("  " + text[:160].replace("\n", " ") + ("..." if len(text) > 160 else ""))
            if not self.ask("Save anyway? [y/n] ").strip().lower().startswith("y"):
                self.say("Not saved. Regenerate in ChatGPT and copy the new reply, then press Enter (or s to skip).")
                return
        self.pos += 1
        self.save(self.record(self.current, status, "" if status == "no_reasoning" else text, warns, self.pos))
        self.drift = self.drift + 1 if warns else 0
        done, left, today = self.counts()
        self.say(f"Saved {status} ({len(text.split())} words). {today} today, {left:,} remaining.")
        self.current, self.state = self.next_case(), CASE_READY
        if self.since_upload >= self.upload_every:
            self.upload()
        if self.drift >= DRIFT_RUN:
            self.state = NEED_CHAT
            self.say(f"{DRIFT_RUN} replies in a row had format warnings: the chat is drifting. Start a new chat NOW: "
                     "p, paste, wait for READY, n.")
        elif self.pos >= self.chat_every:
            self.state = NEED_CHAT
            self.say(f"{self.pos} cases in this chat. Start a new chat: p, paste the prompt, wait for READY, then n.")
        elif self.current is not None:
            self.say("Press Enter for the next case.")

    def cmd_prompt(self) -> None:
        self.copy(self.prompt_body)
        self.say("Prompt copied. Paste it into a NEW chat, wait for READY, then press n.")

    def cmd_new_chat(self) -> None:
        self.chat_index = (self.chat_index or 0) + 1
        self.pos, self.drift = 0, 0
        self.state = CASE_READY
        self.say(f"Chat {self.chat_index}. Make sure you pasted the prompt (p) and ChatGPT replied READY. "
                 "Press Enter to copy the next case.")

    def cmd_skip(self) -> None:
        if self.current is None:
            self.say("Nothing to skip.")
            return
        reason = self.ask(f"Reason for skipping {self.current['doc_id']}: ").strip()
        if not reason:
            self.say("Not skipped (a reason is required).")
            return
        self.save(self.record(self.current, "skipped", "", [f"skipped: {reason}"], None))
        self.say(f"Skipped {self.current['doc_id']}.")
        self.current = self.next_case()
        if self.state == WAIT_REPLY:
            self.state = CASE_READY

    def cmd_bad(self) -> None:
        last = next((r for r in reversed(self.records) if r["status"] in ("ok", "no_reasoning")
                     and self.eff.get(r["doc_id"]) is r), None)
        if last is None:
            self.say("No saved reply to mark.")
            return
        prev = last["response"][:100].replace("\n", " ")
        if not self.ask(f"Mark {last['doc_id']} ({last['status']}: {prev}...) as bad? [y/n] ").strip().lower().startswith("y"):
            return
        self.save(dict(last, status="bad", timestamp_utc=now_utc(), warnings=["marked bad"]))
        self.deferred.add(last["doc_id"])
        self.say(f"Marked bad; {last['doc_id']} will be redone in your next session.")

    def cmd_recopy(self) -> None:
        if self.state == WAIT_REPLY:
            self.copy_case()
        else:
            self.say("No case is waiting for a reply.")

    def cmd_upload(self) -> None:
        self.upload()

    # -- upload
    def upload(self) -> bool:
        if not self.out_path.exists() or not self.out_path.stat().st_size:
            self.say("Nothing to upload yet.")
            return True
        data = self.out_path.read_bytes()
        local = parse_records(data, str(self.out_path))
        try:
            remote_bytes = self.hub.download(self.remote_path)
        except Exception as e:
            self.say(f"WARNING: upload skipped, could not reach the Hub ({type(e).__name__}: {e}). "
                     "Keep working; I will retry at the next checkpoint.")
            return False
        remote = parse_records(remote_bytes, "Hub copy") if remote_bytes else []
        extra = keys(remote) - keys(local)
        if extra:
            saved = self.root / "backups" / f"remote_{self.out_path.stem}_{dt.datetime.now():%Y%m%d_%H%M%S}.jsonl"
            saved.parent.mkdir(exist_ok=True)
            saved.write_bytes(remote_bytes)
            self.say(f"UPLOAD REFUSED: the Hub copy of {self.remote_path} has {len(extra)} record(s) your local "
                     f"file lacks (e.g. {sorted(extra)[0][0]}). Nothing was overwritten.\n"
                     f"  The Hub copy is saved at {saved}.\n"
                     f"  To merge it into your file: quit (q is safe), then run\n"
                     f"    python teacher_helper.py --me {self.name} --task {self.task} --merge-from \"{saved}\"\n"
                     f"  If unsure, send both files to Uzair (HOW_TO_RUN.md step 7).")
            self.since_upload = 0     # don't retry every case; next checkpoint or u
            return False
        if remote_bytes == data:
            self.say(f"Hub copy is up to date ({len(local)} records).")
            self.since_upload = 0
            return True
        msg = f"{self.name} ({self.task}): {len(local)} records (+{len(local) - len(remote)})"
        try:
            self.hub.upload(data, self.remote_path, msg)
            check = self.hub.download(self.remote_path)
        except Exception as e:
            self.say(f"WARNING: upload failed ({type(e).__name__}: {e}). Keep working; I will retry later.")
            return False
        if check is None or len(check) != len(data) or sha256(check) != sha256(data):
            self.say("WARNING: upload could not be verified (size or SHA-256 differs). Press u to retry.")
            return False
        self.since_upload = 0
        self.say(f"uploaded {len(local)} records, verified")
        return True


def merge_from(out_path: Path, other: Path) -> None:
    mine = parse_records(out_path.read_bytes(), str(out_path)) if out_path.exists() else []
    theirs = parse_records(other.read_bytes(), str(other))
    merged = merge_records(mine, theirs)
    if out_path.exists():
        shutil.copy2(out_path, out_path.with_name(out_path.name + f".before_merge_{dt.datetime.now():%Y%m%d_%H%M%S}"))
    tmp = out_path.with_suffix(".tmp")
    tmp.write_text("".join(dumps(r) for r in merged), encoding="utf-8", newline="\n")
    tmp.replace(out_path)
    print(f"merged: {len(mine)} local + {len(theirs)} from {other.name} -> {len(merged)} records in {out_path}")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--me", required=True)
    ap.add_argument("--task", choices=["criminal", "family"], help="default: your own domain in team.json")
    ap.add_argument("--queue", help="optional; must match your queue in team.json")
    ap.add_argument("--chat-every", type=int, default=20)
    ap.add_argument("--upload-every", type=int, default=25)
    ap.add_argument("--root", type=Path, default=HERE.parent)
    ap.add_argument("--merge-from", type=Path)
    a = ap.parse_args(argv)
    team = json.loads((HERE / "team.json").read_text(encoding="utf-8"))
    if a.me not in team["members"]:
        raise SystemExit(f"--me must be one of: {', '.join(team['members'])}")
    task = a.task or team["members"][a.me]["domain"]
    paths = task_paths(team, a.me, task)
    spec = paths["queue"]
    if a.queue and Path(a.queue).as_posix() not in (spec, Path(spec).name) and \
            not re.fullmatch(re.escape(spec).replace(r"\{n\}", r"\d+"), Path(a.queue).as_posix()):
        raise SystemExit(f"--queue {a.queue} does not match your queue in team.json ({spec})")
    if a.merge_from:
        merge_from(a.root / paths["local"], a.merge_from)
        return
    import pyperclip
    s = Session(a.me, team, a.root, HERE / "prompt.txt", Hub(team["repo"]), pyperclip.copy, pyperclip.paste,
                chat_every=a.chat_every, upload_every=a.upload_every, task=task)
    s.start()
    if s.block_finished():
        return
    try:
        while s.handle(s.ask("> ")):
            pass
    except (KeyboardInterrupt, EOFError):
        s.say("\nQuitting: uploading first.")
        s.upload()
        s.backup()


if __name__ == "__main__":
    sys.exit(main())
