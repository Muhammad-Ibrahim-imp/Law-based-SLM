import hashlib
from pathlib import Path

import pandas as pd

from scripts.teacher_queue import build_queues as bq

PROMPT_SHA256 = "19001385a5c64128519aefa1e3c972a44974c7e48ab6f1187ac3bebbf3a9d241"
TQ = Path(__file__).resolve().parents[1] / "scripts" / "teacher_queue"


def test_prompt_is_verbatim():
    raw = (TQ / "prompt.txt").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PROMPT_SHA256
    assert raw.startswith(b"prompt_version: v1\n\nYou are a legal reasoning analyst.") and b"\r" not in raw


def test_round_robin_prefix_balance():
    out = bq.round_robin({"b": [1, 2, 3], "a": [10, 20], "c": [100]})
    assert out == [10, 1, 100, 20, 2, 3]


def _docs(n_states=3, per=12, fed=12):
    rows = []
    for s in [f"S{i}" for i in range(n_states)] + ["federal"]:
        for k in range(fed if s == "federal" else per):
            rows.append({"doc_id": f"{s}-{k}", "jurisdiction": s, "year": 2015 + k % 9, "chars": 5000 + k,
                         "court_level": "state_supreme"})
    d = pd.DataFrame(rows)
    return d.assign(era=d.year.map(bq.era))


def test_order_family_newest_first_within_state_and_balanced():
    order = bq.order_family(_docs())
    first = order[:4]
    assert sorted(x.split("-")[0] for x in first) == ["S0", "S1", "S2", "federal"]
    years = _docs().set_index("doc_id").year
    s0 = [years[x] for x in order if x.startswith("S0")]
    assert s0 == sorted(s0, reverse=True)


def test_criminal_split_deterministic_disjoint_and_capped():
    d = _docs(fed=40)
    a1, b1, dropped = bq.split_criminal(d, 0.2)
    a2, b2, _ = bq.split_criminal(d.sample(frac=1, random_state=1), 0.2)
    assert (a1, b1) == (a2, b2)
    assert not set(a1) & set(b1)
    for q in (a1, b1):
        fed = sum(x.startswith("federal") for x in q)
        assert fed <= 0.2 * len(q) + 1e-9 and fed > 0
    nonfed = [x for x in a1 + b1 if not x.startswith("federal")]
    assert len(nonfed) == 36 and abs(len([x for x in a1 if not x.startswith("fed")]) - 18) <= 1
    assert dropped["A"] + dropped["B"] == 40 - sum(x.startswith("federal") for x in a1 + b1)


def test_eligibility_filters():
    base = dict(domain="criminal", doc_type="case", case_subtype="opinion", metadata_source="text_inferred",
                year=2019, court_level="state_appellate", chars=5000, fam_sel=-1, cri_sel=0,
                nondict=0.01, words=1000, strict_family=False, jurisdiction="Ohio")
    variants = {"ok": {}, "val": {"cri_sel": 1}, "order": {"case_subtype": "order"},
                "dissent": {"case_subtype": "dissent"}, "memo": {"case_subtype": "memorandum"},
                "nometa": {"metadata_source": "unknown"}, "old": {"year": 2014}, "future": {"year": 3017},
                "trial": {"court_level": "state_trial"}, "ocr": {"nondict": 0.05},
                "ocr_short": {"nondict": 0.05, "words": 200}, "long": {"chars": 40001},
                "both": {}}
    rows = [dict(base, doc_id=k, **v) for k, v in variants.items()]
    rows.append(dict(base, doc_id="both", domain="family", fam_sel=0, strict_family=True))
    rows.append(dict(base, doc_id="fam_loose", domain="family", fam_sel=0, strict_family=False))
    out, counts = bq.eligibility(pd.DataFrame(rows), 2015)
    assert set(out["criminal"].doc_id) == {"ok", "memo", "ocr_short"}
    assert set(out["family"].doc_id) == {"both"}
    assert counts["criminal"][-1][1] == 3


def test_swrr_every_prefix_proportional():
    out = bq.swrr({"a": list(range(100)), "b": list(range(100, 200))}, {"a": 3.0, "b": 1.0})
    for p in range(1, 80):
        na = sum(x < 100 for x in out[:p])
        assert abs(na - 0.75 * p) <= 1
    assert sorted(out) == list(range(200))


def test_alpha_zero_is_equal_turns():
    g = {"x": [1, 2, 3, 4], "y": [5]}
    assert bq.swrr(g, bq.state_weights(g, 0.0)) == bq.round_robin(g) == [1, 5, 2, 3, 4]
    assert bq.state_weights(g, 0.5) == {"x": 2.0, "y": 1.0}


def test_criminal_federal_share_in_every_block():
    d = _docs(n_states=5, per=200, fed=400)
    a, b, _ = bq.split_criminal(d, 0.2, block=50, alpha=0.5)
    for q in (a, b):
        for p in (50, 100, 250, 500):
            assert sum(x.startswith("federal") for x in q[:p]) == p // 5


# ---------------------------------------------------------------- helper (clipboard and Hub faked)
import json as _json  # noqa: E402
import sys as _sys  # noqa: E402

import pytest  # noqa: E402

_sys.path.insert(0, str(TQ))
import merge_outputs as mo  # noqa: E402
import teacher_helper as th  # noqa: E402

GOOD = " ".join(["The court asked whether the statute applied to the facts and held that it did."] * 15)
TEAM = {"repo": "x/y", "model": "GPT-6.2 Astra",
        "members": {"ibrahim": {"domain": "criminal", "queue": "queues/criminal_A_part{n}.jsonl",
                                "output": "outputs/ibrahim.jsonl"}}}


class FakeHub:
    def __init__(self):
        self.files, self.fail, self.last_message = {}, False, None

    def download(self, path):
        if self.fail:
            raise ConnectionError("offline")
        return self.files.get(path)

    def upload(self, data, path, message):
        if self.fail:
            raise ConnectionError("offline")
        self.files[path] = bytes(data)
        self.last_message = message


class Clip:
    def __init__(self):
        self.v = ""

    def copy(self, s):
        self.v = s

    def paste(self):
        return self.v


def _queue(root, n_parts=2, per=3):
    (root / "queues").mkdir()
    rank = 0
    for p in range(1, n_parts + 1):
        with open(root / "queues" / f"criminal_A_part{p}.jsonl", "w", encoding="utf-8") as fh:
            for _ in range(per):
                rank += 1
                fh.write(_json.dumps({"rank": rank, "doc_id": f"d{rank}", "domain": "criminal", "jurisdiction": "Ohio",
                                      "court_level": "state_appellate", "year": 2020, "chars": 10,
                                      "text_sha256": "", "text": f"case text number {rank} " * 20}) + "\n")


def _session(root, answers=(), hub=None, **kw):
    if not (root / "queues").exists():
        _queue(root)
    clip, hub = Clip(), hub or FakeHub()
    hub.files.setdefault("tools/prompt.txt", (TQ / "prompt.txt").read_bytes())
    said, ans = [], list(answers)
    s = th.Session("ibrahim", TEAM, root, TQ / "prompt.txt", hub, clip.copy, clip.paste,
                   ask=lambda _: ans.pop(0) if ans else "y", say=said.append, **kw)
    return s, clip, hub, said


def _do_case(s, clip, reply):
    s.handle("")                 # copy the case
    clip.copy(reply)             # the user copies ChatGPT's reply
    s.handle("")                 # take the reply


def test_validators():
    case_text = "the facts of the case are these and more"
    case = f"Case ID: d1\n\n{case_text}"
    body = th.read_prompt(TQ / "prompt.txt")[1]
    v = lambda r: th.validate(r, case, case_text, body)  # noqa: E731
    assert v(case)[2] and v("READY")[2] and v("")[2] and v(body)[2]
    assert v("the facts of the case are these")[2]           # part of the case text
    assert v("NO_REASONING_EXTRACTABLE") == ("no_reasoning", [], None)
    assert v(GOOD) == ("ok", [], None)
    st, w, err = v("Sure! Here is the pattern:\n# Title\n- point one\n1. step " + GOOD)
    assert err is None and {"markdown heading", "bullet list", "numbered list"} <= set(w)
    assert any("preamble" in x for x in w)
    assert any("words" in x for x in v("The court held the rule applied to these facts.")[1])


def test_session_saves_resumes_and_continues_into_part2(tmp_path):
    s, clip, hub, said = _session(tmp_path, upload_every=100)
    s.start()
    s.handle("n")
    for i in range(4):
        _do_case(s, clip, GOOD + f" Case {i}.")
    recs = th.parse_records((tmp_path / "outputs_ibrahim.jsonl").read_bytes())
    assert [r["doc_id"] for r in recs] == ["d1", "d2", "d3", "d4"]          # d4 is in part 2
    assert [r["position_in_chat"] for r in recs] == [1, 2, 3, 4] and {r["chat_index"] for r in recs} == {1}
    assert recs[0]["model"] == "GPT-6.2 Astra" and recs[0]["prompt_version"] == "v1"
    assert recs[0]["response_sha256"] == th.sha256(recs[0]["response"])
    s2, *_ = _session(tmp_path)
    s2.start()
    assert s2.current["doc_id"] == "d5" and s2.chat_index == 1
    s2.handle("n")
    assert s2.chat_index == 2


def test_bad_mark_redone_next_session_and_skip(tmp_path):
    s, clip, hub, said = _session(tmp_path, answers=["y", "y", "not a case"])
    s.start()
    s.handle("n")
    _do_case(s, clip, GOOD + " one.")
    s.handle("b")                                # confirm: y
    assert s.current["doc_id"] == "d2"
    s.handle("s")                                # skip d2, reason "not a case"
    assert s.current["doc_id"] == "d3"
    s2, clip2, _, said2 = _session(tmp_path)
    s2.start()
    assert s2.current["doc_id"] == "d1"          # the bad one comes back first
    s2.handle("n")
    _do_case(s2, clip2, GOOD + " one.")          # identical to the bad reply: refused
    assert "d1" not in s2.eff and any("marked bad" in m for m in said2)
    clip2.copy(GOOD + " redone.")
    s2.handle("")
    assert s2.eff["d1"]["response"].endswith("redone.") and "d2" in s2.eff
    assert s2.eff["d2"]["status"] == "skipped" and s2.eff["d2"]["warnings"] == ["skipped: not a case"]


def test_drift_guard_and_chat_limit(tmp_path):
    _queue(tmp_path, n_parts=1, per=8)
    s, clip, hub, said = _session(tmp_path, chat_every=5)
    s.start()
    s.handle("n")
    for i in range(3):
        _do_case(s, clip, "## Heading\n" + GOOD + f" {i}")   # warning; ask -> 'y' saves
    assert s.state == th.NEED_CHAT and any("drifting" in m for m in said)
    s.handle("")
    assert s.pos == 3                             # Enter does nothing until n
    s.handle("n")
    assert s.pos == 0 and s.state == th.CASE_READY and s.chat_index == 2
    for i in range(5):
        _do_case(s, clip, GOOD + f" clean {i}")
    assert s.state == th.NEED_CHAT and any("5 cases in this chat" in m for m in said)


def test_upload_refuses_when_remote_has_more(tmp_path):
    s, clip, hub, said = _session(tmp_path, upload_every=2)
    s.start()
    s.handle("n")
    _do_case(s, clip, GOOD + " a.")
    _do_case(s, clip, GOOD + " b.")                # checkpoint -> upload
    assert any("uploaded 2 records, verified" in m for m in said)
    assert hub.last_message == "ibrahim (criminal): 2 records (+2)"
    other = th.parse_records(hub.files["outputs/ibrahim.jsonl"])
    other.append(dict(other[0], doc_id="d9", response_sha256="zzz"))
    hub.files["outputs/ibrahim.jsonl"] = "".join(th.dumps(r) for r in other).encode()
    before = hub.files["outputs/ibrahim.jsonl"]
    assert s.upload() is False and hub.files["outputs/ibrahim.jsonl"] == before
    assert any("UPLOAD REFUSED" in m for m in said)
    saved = next((tmp_path / "backups").glob("remote_*.jsonl"))
    th.merge_from(tmp_path / "outputs_ibrahim.jsonl", saved)
    s2, *_ = _session(tmp_path, hub=hub)
    assert s2.upload() is True and len(th.parse_records(hub.files["outputs/ibrahim.jsonl"])) == 3


def test_upload_network_failure_keeps_working(tmp_path):
    hub = FakeHub()
    s, clip, _, said = _session(tmp_path, hub=hub, upload_every=1)
    s.start()
    s.handle("n")
    hub.fail = True
    _do_case(s, clip, GOOD + " a.")
    assert any("retry" in m for m in said) and s.eff
    hub.fail = False
    _do_case(s, clip, GOOD + " b.")
    assert len(th.parse_records(hub.files["outputs/ibrahim.jsonl"])) == 2


def test_cli_refuses_wrong_queue():
    with pytest.raises(SystemExit, match="does not match"):
        th.main(["--me", "ibrahim", "--queue", "queues/criminal_B_part1.jsonl"])
    with pytest.raises(SystemExit, match="must be one of"):
        th.main(["--me", "nobody"])


def test_merge_keeps_latest_non_bad_and_flags():
    def rec(d, who, status, resp, ts, pos=1, warn=()):
        return {"doc_id": d, "rank": 1, "domain": "criminal", "annotator": who, "model": "m", "prompt_version": "v1",
                "chat_index": 1, "position_in_chat": pos, "timestamp_utc": ts, "status": status, "response": resp,
                "response_sha256": th.sha256(resp), "warnings": list(warn)}
    files = {"ibrahim": [rec("a", "ibrahim", "ok", "first", "2026-01-01T00:00:00Z"),
                         rec("a", "ibrahim", "bad", "first", "2026-01-01T00:01:00Z"),
                         rec("a", "ibrahim", "ok", "second", "2026-01-01T00:02:00Z", warn=["x"]),
                         rec("b", "ibrahim", "ok", "bee", "2026-01-01T00:03:00Z", pos=22),
                         rec("zz", "ibrahim", "ok", "foreign", "2026-01-01T00:04:00Z")],
             "abdur_rehman": [rec("b", "abdur_rehman", "ok", "bee2", "2026-01-02T00:00:00Z")]}
    queues = {"ibrahim": {"a": {"jurisdiction": "Ohio", "year": 2020}, "b": {}}, "abdur_rehman": {"c": {}}}
    out, lines = mo.merge(files, queues)
    by = {r["doc_id"]: r for r in out}
    assert by["a"]["response"] == "second" and by["a"]["jurisdiction"] == "Ohio"
    assert by["b"]["annotator"] == "abdur_rehman"                 # conflict: latest kept
    text = "\n".join(lines)
    assert "Conflicts (same doc_id done by more than one person; latest kept): 1" in text
    assert "1 doc_ids not in their queue: zz" in text and "ibrahim: 1 doc_ids with more than one" in text


# ---------------------------------------------------------------- family blocks for criminal people
TEAM2 = {"repo": "x/y", "model": "GPT-6.2 Astra", "members": {
    "uzair": {"domain": "family", "queue": "queues/family.jsonl", "output": "outputs/uzair.jsonl"},
    "ibrahim": {"domain": "criminal", "queue": "queues/criminal_A_part{n}.jsonl", "output": "outputs/ibrahim.jsonl"}}}
ASSIGN = {"family": {"uzair": [[1, 4]], "ibrahim": [[5, 7], [9, 9]]}}


def _family_queue(root, name, ranks):
    (root / "queues").mkdir(exist_ok=True)
    with open(root / "queues" / name, "w", encoding="utf-8") as fh:
        for k in ranks:
            fh.write(_json.dumps({"rank": k, "doc_id": f"f{k}", "domain": "family", "jurisdiction": "Iowa",
                                  "court_level": "state_appellate", "year": 2021, "chars": 10, "text_sha256": "",
                                  "text": f"family case number {k} " * 20}) + "\n")


def test_task_paths_and_ranges():
    assert th.in_ranges(5, [[5, 7]]) and th.in_ranges(9, [[5, 7], [9, 9]]) and not th.in_ranges(8, [[5, 7], [9, 9]])
    assert th.task_paths(TEAM2, "ibrahim", "criminal")["output"] == "outputs/ibrahim.jsonl"
    fam = th.task_paths(TEAM2, "ibrahim", "family")
    assert fam == {"queue": "queues/family_ibrahim.jsonl", "output": "outputs/ibrahim_family.jsonl",
                   "local": "outputs_ibrahim_family.jsonl"}
    assert th.task_paths(TEAM2, "uzair", "family")["output"] == "outputs/uzair.jsonl"
    with pytest.raises(SystemExit, match="no criminal queue"):
        th.task_paths(TEAM2, "uzair", "criminal")


def test_family_block_serves_only_assigned_unclaimed_ranks_then_stops(tmp_path):
    _family_queue(tmp_path, "family_ibrahim.jsonl", range(5, 11))          # file holds 5-10; assigned 5-7, 9
    hub = FakeHub()
    hub.files["tools/prompt.txt"] = (TQ / "prompt.txt").read_bytes()
    taken = {"doc_id": "f6", "rank": 6, "domain": "family", "annotator": "uzair", "model": "m", "prompt_version": "v1",
             "chat_index": 1, "position_in_chat": 1, "timestamp_utc": "2026-01-01T00:00:00Z", "status": "ok",
             "response": "x", "response_sha256": th.sha256("x"), "warnings": []}
    hub.files["outputs/uzair.jsonl"] = th.dumps(taken).encode()
    clip, said = Clip(), []
    s = th.Session("ibrahim", TEAM2, tmp_path, TQ / "prompt.txt", hub, clip.copy, clip.paste,
                   ask=lambda _: "y", say=said.append, task="family", assignments=ASSIGN)
    assert [c["rank"] for c in s.queue] == [5, 6, 7, 9]
    s.start()
    assert s.taken == {"f6"} and s.counts()[1] == 3 and any("already done by someone else" in m for m in said)
    s.handle("n")
    served = []
    for i in range(3):
        served.append(s.current["doc_id"])
        s.handle("")
        clip.copy(GOOD + f" fam {i}.")
        alive = s.handle("")
    assert served == ["f5", "f7", "f9"] and alive is False
    assert any("family block finished, ask Uzair for more" in m for m in said)
    assert not (tmp_path / "outputs_ibrahim.jsonl").exists()               # criminal output untouched
    recs = th.parse_records((tmp_path / "outputs_ibrahim_family.jsonl").read_bytes())
    assert [r["doc_id"] for r in recs] == ["f5", "f7", "f9"] and {r["domain"] for r in recs} == {"family"}
    assert len(th.parse_records(hub.files["outputs/ibrahim_family.jsonl"])) == 3   # uploaded on the way out
    s2 = th.Session("ibrahim", TEAM2, tmp_path, TQ / "prompt.txt", hub, clip.copy, clip.paste,
                    ask=lambda _: "y", say=said.append, task="family", assignments=ASSIGN)
    s2.start()
    assert s2.current is None and s2.block_finished()                     # nothing left next time either


def test_family_without_assignment_refused(tmp_path):
    _family_queue(tmp_path, "family_ibrahim.jsonl", range(5, 8))
    with pytest.raises(SystemExit, match="no family ranks"):
        th.Session("ibrahim", TEAM2, tmp_path, TQ / "prompt.txt", FakeHub(), None, None,
                   task="family", assignments={"family": {"uzair": [[1, 4]]}})


def test_merge_flags_family_outside_ranges():
    def rec(d, rank, who):
        return {"doc_id": d, "rank": rank, "domain": "family", "annotator": who, "model": "m", "prompt_version": "v1",
                "chat_index": 1, "position_in_chat": 1, "timestamp_utc": "2026-01-01T00:00:00Z", "status": "ok",
                "response": d, "response_sha256": th.sha256(d), "warnings": []}
    full = {f"f{k}": {"rank": k, "jurisdiction": "Iowa", "year": 2021} for k in range(1, 11)}
    files = {"uzair": [rec("f1", 1, "uzair")], "ibrahim_family": [rec("f5", 5, "ibrahim"), rec("f8", 8, "ibrahim"),
                                                                  rec("zz", 99, "ibrahim")]}
    out, lines = mo.merge(files, {"uzair": full, "ibrahim_family": full}, ranges={"uzair": [[1, 4]], "ibrahim_family": [[5, 7]]})
    text = "\n".join(lines)
    assert "ibrahim_family: 0 doc_ids with more than one non-bad record (latest kept); 1 doc_ids not in their queue: zz; " \
           "1 outside their assigned ranks: f8" in text
    assert "uzair: 0 doc_ids with more than one non-bad record (latest kept); 0 doc_ids not in their queue; 0 outside" in text
    assert "| ibrahim_family | 3 | 3 | 3 | 0 | 0 | 0 | 3 | 100.0% |" in text   # queue = assigned ranks only
