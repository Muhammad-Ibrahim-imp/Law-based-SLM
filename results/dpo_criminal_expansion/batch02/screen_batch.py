"""Screen batch 02 against both pilot shards and the pinned historical corpora."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "pilot80"
sys.path.insert(0, str(PILOT))
import screen as pilot

PILOT_PROMPTS = [PILOT / f"shard_{letter}/prompts.jsonl" for letter in "AB"]
EXCLUDED = {
    "CR-R2-W02-0001": "Same arraignment silence and default plea as CR-T0007.",
    "CR-R2-W02-0004": "Defense-witness funding and compulsory process too close to CR-R03-10705.",
    "CR-R2-W02-0014": "Reserve. Keep this wave focused on live procedural decisions.",
    "CR-R2-W02-0040": "Hold out the New York omitted-ground case because it is close to the older Maine postconviction scenario CR-R03-10295.",
    "CR-R2-W02-0050": "Reserve. Previous-application digitization is close to the file-access question retained as CR-R2-W02-0049.",
    "CR-R2-W02-0064": "Reserve. Voluntary testimony and scope of cross-examination are already represented in the pilot.",
    "CR-R2-W02-0065": "Hold out the compensatory-fine question because the nearest SFT passage is State v. Toth, an Oregon case on compensatory fines and restitution.",
}


def drafts():
    for i, line in enumerate((HERE / "drafts.txt").read_text(encoding="utf-8-sig").splitlines(), 1):
        kind, jurisdiction, section, topic, prompt, answer = line.split("|")
        head = section.split("(")[0]
        if jurisdiction == "RI":
            state, citation = "Rhode Island", f"R.I. Gen. Laws § {section}"
            chapter = head.rsplit("-", 1)[0]
            url = f"https://webserver.rilegislature.gov/Statutes/TITLE12/{chapter}/{head}.htm"
        elif jurisdiction == "OH":
            state, citation = "Ohio", f"Ohio Rev. Code § {section}"
            url = f"https://codes.ohio.gov/ohio-revised-code/section-{head}"
        elif jurisdiction == "NY":
            state, citation = "New York", f"N.Y. Crim. Proc. Law § {section}"
            url = f"https://www.nysenate.gov/legislation/laws/CPL/{head}"
        elif jurisdiction == "IA":
            state, citation = "Iowa", f"Iowa Code § {section}"
            url = "https://www.legis.iowa.gov/docs/code/822.pdf"
        else:
            assert jurisdiction == "OR"
            state, citation = "Oregon", f"Or. Rev. Stat. § {section}"
            url = "https://www.oregonlegislature.gov/bills_laws/ors/ors137.html"
        yield dict(id=f"CR-R2-W02-{i:04}", domain="criminal", type=pilot.TYPES[kind], state=state,
                   jurisdiction="state", subtopic=topic, prompt=prompt, expected_answer=answer,
                   governing_law=citation, source_url=url)


def freeze(rows):
    exact = json.loads((HERE / "exact_overlap.json").read_bytes())
    near = json.loads((HERE / "near_overlap.json").read_bytes())
    hashes = {r["id"]: hashlib.sha256(r["prompt"].encode()).hexdigest() for r in rows}
    assert hashes == exact["prompt_sha256"] == {r["id"]: r["prompt_sha256"] for r in near["nearest"]}
    assert all(str(f.relative_to(pilot.exact.ROOT)) in {s["source"] for s in exact["sources"]}
               for f in PILOT_PROMPTS)
    approved = [r for r in rows if r["id"] not in EXCLUDED]
    ids = {r["id"] for r in approved}
    assert len(approved) == len(ids) == 60
    assert not any(ids.intersection(s["first_matching_line"]) for s in exact["sources"])
    assert not any(len(ids.intersection(flag)) > 1 for flag in exact["shared_candidate_phrases"])
    fields = {
        "prompts.jsonl": ("id", "domain", "type", "state", "jurisdiction", "prompt"),
        "keys.jsonl": ("id", "subtopic", "governing_law", "expected_answer", "source_url"),
    }
    for name, columns in fields.items():
        payload = "".join(json.dumps({k: r[k] for k in columns}, ensure_ascii=False) + "\n"
                          for r in approved).encode()
        path = HERE / name
        assert payload.startswith(path.read_bytes()), f"Previously frozen rows changed in {name}"
        path.write_bytes(payload)
    files = [*fields, "exact_overlap.json", "near_overlap.json"]
    manifest = dict(author="GPT-6.2 Sol", approved=len(approved),
                    types=Counter(r["type"] for r in approved), states=Counter(r["state"] for r in approved),
                    excluded=EXCLUDED, historical_files=len(exact["sources"]),
                    historical_scenarios=near["old_evaluations"], sft_passages=near["training_passages"],
                    sha256={name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in files})
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")
    print(json.dumps(manifest, indent=2))


def run():
    history = pilot.history
    pilot.history = lambda: iter([*history(), *PILOT_PROMPTS])
    pilot.HERE = HERE
    rows = list(drafts())
    assert len({r["id"] for r in rows}) == len({r["prompt"] for r in rows}) == len(rows)
    pilot_rows = [json.loads(line) for file in PILOT_PROMPTS for line in file.read_bytes().splitlines()]
    assert len({r["id"] for r in pilot_rows}) == len(pilot_rows) == 80
    assert not {r["prompt"] for r in pilot_rows}.intersection(r["prompt"] for r in rows)
    if "--freeze" in sys.argv:
        freeze(rows)
    elif "--exact" in sys.argv:
        pilot.screen(rows)
    else:
        pilot.near.candidate_rows = lambda _: rows
        pilot.near.prior_prompts = pilot.historical_scenarios
        pilot.near.report_path = lambda *_: HERE / "near_overlap.json"
        pilot.near.main()


if __name__ == "__main__":
    run()
