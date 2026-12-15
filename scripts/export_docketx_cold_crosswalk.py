"""Crosswalk pinned DocketX NY opinion IDs against existing COLD snapshots."""
from __future__ import annotations
import gzip,json,re,hashlib
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path('production-data/courtlistener-opinions-stage')
SHARD=ROOT/'docketx-nycoa-recent/source/opinions-2026-06-30.jsonl.gz'
OUT=ROOT/'docketx-nycoa-recent/cold-source-id-crosswalk.jsonl'

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def main():
    ids={}
    for d in ('cold-published-2000plus-raw','cold-2010-raw'):
        for p in (ROOT/d).rglob('*.txt'):
            m=re.match(r'(\d+)-',p.name)
            if m: ids.setdefault(m.group(1),[]).append(str(p))
    for p in ROOT.glob('cold-*.jsonl'):
        for line in p.open(encoding='utf-8',errors='replace'):
            try:
                x=json.loads(line); oid=str(x.get('cl_opinion_id') or x.get('opinion_id') or '')
                m=re.search(r'/opinion/(\d+)',str(x.get('source_url') or ''))
                if not oid and m: oid=m.group(1)
                if oid: ids.setdefault(oid,[]).append(str(p))
            except Exception: pass
    tmp=OUT.with_suffix('.jsonl.part'); count=0; courts={}; years={}
    with gzip.open(SHARD,'rt',encoding='utf-8',errors='replace') as src,tmp.open('w',encoding='utf-8',newline='\n') as dst:
        for line in src:
            try: row=json.loads(line)
            except Exception: continue
            extra=row.get('extra') or {}; oid=str(extra.get('cl_opinion_id') or '')
            if not oid or oid not in ids: continue
            date=str(row.get('date') or '')
            if not date[:4].isdigit() or int(date[:4])<2018: continue
            court=str(row.get('court') or '')
            if court not in {'ny-ny','ny-nycoa','ny-nyappdiv'}: continue
            text=row.get('text') or ''
            cm=re.search(r'\b(\d{4}\s+NY\s+Slip\s+Op\s+\d{1,6})\b',text[:2500],re.I)
            out={'cl_opinion_id':oid,'cluster_id':extra.get('cluster_id'),'court_id':court,'date':date,'citation':cm.group(1) if cm else row.get('citation'),'opinion_type':extra.get('opinion_type'),'existing_cold_paths':ids[oid],'source_revision':'1669cb9e7c25d2a4437b4369d83d25dddd8d98e4','source_license':'DocketX CC0-1.0; CourtListener Public Domain Mark 1.0','dedup_status':'same CourtListener opinion ID already present in COLD raw snapshot','crosswalk_only':True}
            dst.write(json.dumps(out,ensure_ascii=False)+'\n'); count+=1; courts[court]=courts.get(court,0)+1; years[date[:4]]=years.get(date[:4],0)+1
    tmp.replace(OUT)
    summary={'source_shard':str(SHARD),'source_sha256':digest(SHARD),'output':str(OUT),'output_sha256':digest(OUT),'matched_existing_cold_ids':count,'by_court':courts,'by_year':years,'usage':'crosswalk only; no opinion bodies copied','updated_at':datetime.now(timezone.utc).isoformat()}
    OUT.with_suffix('.manifest.json').write_text(json.dumps(summary,indent=2),encoding='utf-8'); print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
