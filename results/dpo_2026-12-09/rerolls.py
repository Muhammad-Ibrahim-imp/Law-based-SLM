"""Create same-prompt attempts and blind ranking packets for verified rerolls."""
import argparse
import hashlib
import json
import random
from pathlib import Path
from functools import lru_cache

from amended_state import state
from blind_pairs import HERE, final_answer, records, write_jsonl
from prefilter import citations, classify

@lru_cache(maxsize=2)
def samples(domain):
    return {r["id"]: r for p in (HERE/"samples"/domain).glob("*/*.jsonl") for r in records(p)}

def original(domain, ident):
    return samples(domain)[ident]

def eligible(q, verdict):
    return (verdict["winner"] == "tie" and not q.get("reroll_seeds")
            and all((verdict["score_"+s] or 0) < 3 for s in "AB"))

def create(domain, batch, limit):
    qs, vs, _ = state(domain)
    used = {q.get("replacement_for") for q in qs.values()}
    excluded = {r["prompt_id"] for r in records(HERE/"post_sampling_exclusions.jsonl")}
    rows = []
    for ident,(m,v) in sorted(vs.items()):
        if ident in used or ident in excluded or not eligible(qs[ident],v):
            continue
        root = qs[ident]
        depth = 1
        while root.get("replacement_for"):
            root = qs[root["replacement_for"]]
            depth += 1
        child = f"{ident[:2]}-R{depth:02}-{10000+int(root['id'].split('-T')[1])}"
        assert child not in qs
        raw = original(domain,ident)
        used_seeds = {s["seed"] for s in raw["samples"]}
        if raw.get("original_second"):
            used_seeds.add(raw["original_second"]["seed"])
        seeds = []
        for n in range(100):
            seed = int.from_bytes(hashlib.sha256(f"reroll/{child}/{n}".encode()).digest()[:4],"big")
            if seed not in used_seeds and seed not in seeds:
                seeds.append(seed)
            if len(seeds)==2:break
        assert len(seeds)==2
        scores = {m[side]:v["score_"+side] for side in "AB"}
        lower = None if scores[0] == scores[1] else min(scores,key=scores.get)
        rows.append(dict(qs[ident],id=child,replacement_for=ident,reroll_seeds=seeds,lower_original=lower))
        if len(rows)==limit:break
    if rows:
        write_jsonl(HERE/"replacements"/domain/f"reroll_{batch}.jsonl",rows)
    print(domain,len(rows))

def order(q):
    indices=list(range(4))
    random.Random("reroll-ranking/"+q["id"]).shuffle(indices)
    return indices

def packet(domain,job):
    manifest=json.loads((HERE/f"sample_manifest_{job}.json").read_bytes())
    qs={q["id"]:q for q in records(HERE/"batch_inputs"/(job+".jsonl"))}
    rows=[]
    for name,digest in manifest["batches"].items():
        path=HERE/"samples"/domain/job/name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
        for r in records(path):
            q=qs[r["id"]]
            if not q.get("reroll_seeds"):continue
            four=original(domain,q["replacement_for"])["samples"]+r["samples"]
            answers=[]
            for idx in order(q):
                raw=four[idx]["text"]; final=final_answer(raw)
                answers.append(dict(final=final,classification=classify(final),citations=citations(raw)))
            rows.append(dict(id=q["id"],prompt=q["prompt"],key=q["expected_answer"],answers=answers))
    write_jsonl(HERE/f"reroll_rank_{job}.jsonl",rows)

def save_rankings(domain,job,filename):
    packet_path=HERE/f"reroll_rank_{job}.jsonl"
    packet={r["id"]:r for r in records(packet_path)}
    entries=list(records(Path(filename)))
    seen=set()
    for entry in entries:
        ident=entry["id"]
        assert ident in packet and ident not in seen
        seen.add(ident)
        assert sorted(entry["best_to_worst"])==[0,1,2,3]
        target=HERE/"reroll_rankings"/domain/(ident+".json")
        target.parent.mkdir(parents=True,exist_ok=True)
        data=json.dumps(entry["best_to_worst"]).encode()
        if target.exists():
            assert target.read_bytes()==data
        else:
            with target.open("xb") as f:f.write(data)

def comparison(domain,q,row,parent):
    # Rank all four final answers best to worst without revealing generation provenance.
    rank=json.loads((HERE/"reroll_rankings"/domain/(q["id"]+".json")).read_bytes())
    assert sorted(rank)==[0,1,2,3] and row["rendered_prompt"]==parent["rendered_prompt"]
    ranked=[order(q)[i] for i in rank]
    new=next(i-2 for i in ranked if i>=2)
    old=next(i for i in reversed(ranked) if i<2)
    if q.get("lower_original") is not None:
        old=q["lower_original"]
    return [row["samples"][new],parent["samples"][old]]

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=["create","packet","rank"])
    cli.add_argument("domain",choices=["criminal","family"])
    cli.add_argument("batch")
    cli.add_argument("--limit",type=int,default=32)
    cli.add_argument("--rank-file")
    args=cli.parse_args()
    if args.action=="create":create(args.domain,args.batch,args.limit)
    elif args.action=="rank":save_rankings(args.domain,args.batch,args.rank_file)
    else:packet(args.domain,args.batch)
