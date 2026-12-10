"""Stream a pinned DocketX/CourtListener NY shard and stage recent NYCOA lead texts.

This is a separate, unreviewed reference corpus. It is not represented as an
official-source snapshot. The compressed source files are retained and hashed.
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, re, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from scripts.collect_courtlistener_bulk_opinions import classify_domain

REV = "1669cb9e7c25d2a4437b4369d83d25dddd8d98e4"
REPO = "docketx/us-caselaw-ny"
FILES = [
    ("data/opinions-2026-06-30.jsonl.gz", "151eaf5c3af04005938012fd4fdac85c9b08f9eee1061cfb57631c02947e539e"),
    ("data/opinions-2026-09-30-delta.jsonl.gz", "6bdb2f90f66d8a938ca40e06153e3164a227cc4b9d1081c88e8459e084e835d7"),
    ("data/opinions-api-2026-11-30-delta.jsonl.gz", "89c3b2ccde88311dfb4ee1819652528a37c4c6686503c6b3dbba8805f22293a4"),
    ("data/opinions-api-2026-12-05-delta.jsonl.gz", "8a4c4ccecf7b6534aac6fd9dd3b0d818f40f6bd8d533dbf90567b14a62a1743d"),
]
BASE = "https://huggingface.co/datasets/" + REPO + "/resolve/" + REV + "/"
OUTDIR = Path("production-data/courtlistener-opinions-stage/docketx-nycoa-recent")
OUTS = {'nycoa': OUTDIR / "nycoa-family-criminal-lead-opinions-2018plus.jsonl", 'appellate_division': OUTDIR / "ny-appellate-division-family-criminal-lead-opinions-2018plus.jsonl", 'combined': OUTDIR / "ny-combined-family-criminal-opinion-packets-2018plus.jsonl"}

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def fetch(rel, expected):
    dest=OUTDIR/'source'/Path(rel).name
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and digest(dest)==expected: return dest
    tmp=dest.with_suffix(dest.suffix+'.part')
    offset=tmp.stat().st_size if tmp.exists() else 0
    headers={'User-Agent':'LawBasedSLMResearch/1.0 (public dataset corpus)'}
    if offset: headers['Range']=f'bytes={offset}-'
    req=urllib.request.Request(BASE+rel,headers=headers)
    h=hashlib.sha256()
    if offset:
        with tmp.open('rb') as old:
            for block in iter(lambda:old.read(1024*1024),b''): h.update(block)
    with urllib.request.urlopen(req,timeout=90) as response:
        if offset and response.status != 206:
            offset=0; h=hashlib.sha256()
        mode='ab' if offset else 'wb'
        with tmp.open(mode) as f:
            while True:
                b=response.read(1024*1024)
                if not b: break
                f.write(b); h.update(b)
    if h.hexdigest()!=expected:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"SHA-256 mismatch for {rel}: {h.hexdigest()}")
    tmp.replace(dest)
    return dest

def norm_cite(s): return re.sub(r'[^a-z0-9]', '', (s or '').lower())

def existing_sources():
    cites=set(); cl_ids=set()
    root=OUTDIR.parent
    for pattern in ('cold-*.jsonl','cap-ad3d/**/*.jsonl'):
        for p in root.glob(pattern):
            for line in p.open(encoding='utf-8',errors='replace'):
                try:
                    x=json.loads(line); c=x.get('citation') or x.get('official_citation')
                    if c: cites.add(norm_cite(c))
                    for field in ('cl_opinion_id','opinion_id','case_id'):
                        if x.get(field) is not None: cl_ids.add(str(x[field]))
                    m=re.search(r'/opinion/(\d+)',str(x.get('source_url') or x.get('source') or ''))
                    if m: cl_ids.add(m.group(1))
                except Exception: pass
    # COLD raw snapshots are keyed by CourtListener opinion IDs in their filenames.
    for dirname in ('cold-published-2000plus-raw','cold-2010-raw'):
        for p in (root/dirname).rglob('*.txt'):
            m=re.match(r'(\d+)-',p.name)
            if m: cl_ids.add(m.group(1))
    return cites,cl_ids

def citation_from_text(text):
    head=text[:1800]
    m=re.search(r'\b(\d{4}\s+NY\s+Slip\s+Op\s+\d{1,6})\b',head,re.I)
    return m.group(1) if m else ''

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--min-year',type=int,default=2018); ap.add_argument('--pause',type=float,default=.2); args=ap.parse_args()
    OUTDIR.mkdir(parents=True,exist_ok=True)
    # Refresh a progressive output from the verified source snapshots; never expose partial JSONL as final.
    tmps={k:p.with_suffix('.jsonl.part') for k,p in OUTS.items()}; outs={k:p.open('w',encoding='utf-8',newline='\n') for k,p in tmps.items()}
    seen=set(); existing,existing_ids=existing_sources(); counts={'read':0,'nycoa_recent':0,'appellate_division_recent':0,'nycoa_domain_candidates':0,'appellate_division_domain_candidates':0,'excluded_non_domain':0,'excluded_existing_citation':0,'excluded_existing_source_id':0,'written_nycoa':0,'written_appellate_division':0,'written_combined_packets':0,'excluded_headnote':0}
    try:
        for rel,sha in FILES:
            src=fetch(rel,sha)
            with gzip.open(src,'rt',encoding='utf-8',errors='replace') as stream:
                for line in stream:
                    counts['read']+=1
                    try: row=json.loads(line)
                    except Exception: continue
                    extra=row.get('extra') or {}
                    court=str(row.get('court') or '')
                    if row.get('doc_type')!='opinion' or row.get('jurisdiction')!='ny' or (court!='ny-ny' and court!='ny-nycoa' and not court.startswith('ny-nyappdiv')): continue
                    date=str(row.get('date') or '')
                    if len(date)<4 or not date[:4].isdigit() or int(date[:4])<args.min_year: continue
                    typ=str(extra.get('opinion_type') or '').lower()
                    kind='nycoa' if court in {'ny-ny','ny-nycoa'} else 'appellate_division'
                    counts['nycoa_recent' if kind=='nycoa' else 'appellate_division_recent']+=1
                    if typ not in {'020lead','015unamimous','010combined'}: continue
                    oid=str(extra.get('cl_opinion_id') or '')
                    cluster=str(extra.get('cluster_id') or '')
                    if oid and oid in existing_ids: counts['excluded_existing_source_id']+=1; continue
                    identity=(oid,cluster)
                    if identity in seen: continue
                    text=row.get('text') or ''
                    citation=row.get('citation') or citation_from_text(text)
                    key=norm_cite(citation)
                    if key and key in existing: counts['excluded_existing_citation']+=1; continue
                    upper=text[:5000].upper()
                    if re.search(r'(^|\n)\s*(HEADNOTES|SYLLABUS)\b',upper): counts['excluded_headnote']+=1; continue
                    domain,evidence=classify_domain(str(row.get('title') or ''),'',text)
                    if domain not in {'family','criminal','both'}: counts['excluded_non_domain']+=1; continue
                    counts['nycoa_domain_candidates' if kind=='nycoa' else 'appellate_division_domain_candidates']+=1
                    seen.add(identity)
                    item={'chunk_id':hashlib.sha256((oid+'|'+cluster+'|'+date).encode()).hexdigest(),'state':'NY','domain':domain,'domain_basis':evidence,'layer':'opinions','authority_level':'state court of last resort' if kind=='nycoa' else 'appellate division','citation':citation,'source_url':row.get('source'),'source_name':'DocketX NY shard (CourtListener mirror)','retrieved_at':datetime.now(timezone.utc).isoformat(),'effective_date':date,'status':'combined_unreviewed' if typ=='010combined' else 'unreviewed','text':text,'court_id':court,'court_name':'New York Court of Appeals' if kind=='nycoa' else court,'cl_opinion_id':extra.get('cl_opinion_id'),'cluster_id':extra.get('cluster_id'),'opinion_type':typ,'text_kind':extra.get('text_kind'),'source_label':extra.get('source_label'),'source_snapshot':REV,'bulk_snapshot':'2026-06-30 plus deltas through 2026-12-05','source_license':'CourtListener Public Domain Mark 1.0; DocketX package CC0-1.0','source_license_url':'https://huggingface.co/datasets/docketx/us-caselaw-ny','text_sha256':hashlib.sha256(text.encode()).hexdigest(),'usage':'reference/retrieval only; not a reviewed holding; subsequent treatment unverified'}
                    target='combined' if typ=='010combined' else kind
                    if target=='combined': item['retrieval_eligibility']='citation crosswalk only until separate writings are identified'
                    outs[target].write(json.dumps(item,ensure_ascii=False)+'\n'); counts['written_combined_packets' if target=='combined' else 'written_nycoa' if kind=='nycoa' else 'written_appellate_division']+=1
            time.sleep(args.pause)
            # checkpoint after each complete source file
            (OUTDIR/'progress.json').write_text(json.dumps({'revision':REV,'counts':counts,'completed_source':rel,'updated_at':datetime.now(timezone.utc).isoformat()},indent=2),encoding='utf-8')
    finally:
        for o in outs.values(): o.close()
    for k,p in OUTS.items(): tmps[k].replace(p)
    domain_counts={}
    for key,path in OUTS.items():
        by_domain={}
        for line in path.open(encoding='utf-8'):
            x=json.loads(line); by_domain[x['domain']]=by_domain.get(x['domain'],0)+1
        domain_counts[key]=by_domain
    manifest={'source_repo':REPO,'source_revision':REV,'source_snapshot':'2026-06-30 base plus deltas through 2026-12-05','source_license':'CourtListener Public Domain Mark 1.0; DocketX CC0-1.0','source_card':'https://huggingface.co/datasets/docketx/us-caselaw-ny','court_filter':'court=ny-ny or ny-nycoa (NY Court of Appeals) and ny-nyappdiv (Appellate Division); jurisdiction=ny; doc_type=opinion','date_filter':f'{args.min_year}-01-01 and later','opinion_part_filter':['020lead','015unamimous','010combined archived separately'],'headnote_rule':'exclude text beginning with explicit HEADNOTES or SYLLABUS markers','domain_rule':'existing high-precision family/criminal tagger; unmatched excluded','dedup_rule':'exclude exact CourtListener opinion IDs found in existing COLD raw snapshots and citation matches found in COLD/CAP JSONL','status':'CourtListener mirror text, unreviewed, reference/retrieval only','counts':counts,'counts_by_domain':domain_counts,'source_files':[{'path':r,'sha256':s} for r,s in FILES],'outputs':{k:{'path':str(p),'sha256':digest(p)} for k,p in OUTS.items()},'updated_at':datetime.now(timezone.utc).isoformat()}
    (OUTDIR/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps(manifest,indent=2))
if __name__=='__main__': main()
