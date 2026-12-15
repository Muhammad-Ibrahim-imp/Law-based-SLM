"""Extract only NYCOA body sections with explicit author/concurrence markers.

The output is a separate unreviewed majority-text candidate package, not a
holding summary and not an official-source snapshot.
"""
from __future__ import annotations
import hashlib, json, re
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path('production-data/courtlistener-opinions-stage/docketx-nycoa-recent')
SOURCE=ROOT/'ny-combined-family-criminal-opinion-packets-2018plus.jsonl'
OUT=ROOT/'nycoa-explicit-majority-text-candidates.jsonl'
MANIFEST=ROOT/'nycoa-explicit-majority-text-candidates.manifest.json'

AUTHOR=re.compile(r'Opinion by (?:Chief )?Judge\s+([A-Z][A-Za-z’\'-]+)\.',re.I)
HEADING=re.compile(r'(?<![A-Za-z])([A-Z][A-Z’\'-]{1,30}),\s*J\.\s*(?:\(([^)]{1,50})\))?\s*:',re.I)
def surname(s): return re.sub(r'[^a-z]','',s.casefold())
def cite(text):
    m=re.search(r'\b(\d{4}\s+NY\s+Slip\s+Op\s+\d{1,6})\b',text[:2500],re.I)
    return m.group(1) if m else ''

def main():
    tmp=OUT.with_suffix('.jsonl.part'); counts={'input':0,'nycoa_domain_inputs':0,'explicit_author_concurrence':0,'excluded_no_explicit_author':0,'excluded_no_clear_author_heading':0,'excluded_dissent_or_concurrence_author':0,'written':0}
    seen=set()
    with SOURCE.open(encoding='utf-8') as src,tmp.open('w',encoding='utf-8',newline='\n') as dst:
        for line in src:
            counts['input']+=1
            try: row=json.loads(line)
            except Exception: continue
            if row.get('court_id') not in {'ny-ny','ny-nycoa'}: continue
            counts['nycoa_domain_inputs']+=1
            text=row.get('text') or ''
            auth=AUTHOR.search(text)
            if not auth:
                counts['excluded_no_explicit_author']+=1; continue
            author=auth.group(1)
            # Require the publisher's explicit concurrence line near the author statement.
            closure=text[auth.start():auth.start()+600]
            if not re.search(r'\bconcur(?:s|red|rence)?\b',closure,re.I):
                counts['excluded_no_explicit_author']+=1; continue
            headings=list(HEADING.finditer(text))
            idx=next((i for i,h in enumerate(headings) if surname(h.group(1))==surname(author)),None)
            if idx is None:
                counts['excluded_no_clear_author_heading']+=1; continue
            start=headings[idx]
            descriptor=(start.group(2) or '').casefold()
            if any(term in descriptor for term in ('dissent','concurr','partial')):
                counts['excluded_dissent_or_concurrence_author']+=1; continue
            end=len(text)
            for h in headings[idx+1:]:
                # A later judge heading marks another writing; stop before it.
                end=h.start(); break
            excerpt=text[start.start():end].strip()
            if len(excerpt)<250: counts['excluded_no_clear_author_heading']+=1; continue
            ident=(str(row.get('cl_opinion_id') or ''),str(row.get('cluster_id') or ''))
            if ident in seen: continue
            seen.add(ident); counts['explicit_author_concurrence']+=1
            item={'chunk_id':hashlib.sha256((ident[0]+'|'+ident[1]+'|majority-text').encode()).hexdigest(),'state':'NY','domain':row.get('domain'),'domain_basis':row.get('domain_basis'),'layer':'opinions','court_id':row.get('court_id'),'court_name':'New York Court of Appeals','effective_date':row.get('effective_date'),'citation':row.get('citation') or cite(text),'cl_opinion_id':row.get('cl_opinion_id'),'cluster_id':row.get('cluster_id'),'opinion_type':row.get('opinion_type'),'opinion_author':author,'author_basis':'CourtListener body ends with explicit “Opinion by Judge” and judges’ concurrence; excerpt starts at matching judge heading','actual_text_type':'court-authored majority opinion section, extractive and unreviewed','text':excerpt,'text_sha256':hashlib.sha256(excerpt.encode()).hexdigest(),'source_name':row.get('source_name'),'source_url':row.get('source_url'),'source_snapshot':row.get('source_snapshot'),'source_license':row.get('source_license'),'source_license_url':row.get('source_license_url'),'status':'unreviewed_majority_text_candidate','holding_retrieval_eligible':False,'subsequent_treatment':'unverified','usage':'reference/retrieval candidate only; not a holding summary; separately signed opinions excluded at the next judge heading'}
            dst.write(json.dumps(item,ensure_ascii=False)+'\n'); counts['written']+=1
    tmp.replace(OUT)
    manifest={'source_path':str(SOURCE),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'output_path':str(OUT),'output_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),'method':'require explicit Opinion by Judge NAME plus concurrence line; isolate matching NAME, J. section up to next judge signature; no holding claim','counts':counts,'updated_at':datetime.now(timezone.utc).isoformat()}
    MANIFEST.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps(manifest,indent=2))
if __name__=='__main__': main()
