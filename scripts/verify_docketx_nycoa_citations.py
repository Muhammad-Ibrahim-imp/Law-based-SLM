"""Crosswalk extracted NYCOA majority candidates to CourtListener citation CSV."""
from __future__ import annotations
import bz2,csv,hashlib,json,re,time,urllib.request
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path('production-data/courtlistener-opinions-stage/docketx-nycoa-recent')
TABLE_URL='https://com-courtlistener-storage.s3-us-west-2.amazonaws.com/bulk-data/citations-2026-09-30.csv.bz2'
TABLE=ROOT/'source'/'citations-2026-09-30.csv.bz2'
CANDIDATES=ROOT/'nycoa-explicit-majority-text-candidates.jsonl'
CROSSWALK=ROOT/'nycoa-cluster-citation-crosswalk.jsonl'
VERIFIED=ROOT/'nycoa-verified-majority-texts.jsonl'
QUARANTINE=ROOT/'nycoa-majority-no-verified-citation.jsonl'

def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def download():
 TABLE.parent.mkdir(parents=True,exist_ok=True)
 if TABLE.exists() and TABLE.stat().st_size==127468518:return
 part=TABLE.with_suffix('.bz2.part'); offset=part.stat().st_size if part.exists() else 0
 headers={'User-Agent':'LawBasedSLMResearch/1.0 public bulk metadata crosswalk'}
 if offset:headers['Range']=f'bytes={offset}-'
 req=urllib.request.Request(TABLE_URL,headers=headers)
 with urllib.request.urlopen(req,timeout=60) as r:
  if offset and r.status!=206:offset=0
  with part.open('ab' if offset else 'wb') as f:
   while True:
    b=r.read(1024*1024)
    if not b:break
    f.write(b)
 if part.stat().st_size!=127468518:raise RuntimeError(f'Unexpected citation table bytes: {part.stat().st_size}')
 part.replace(TABLE)

def main():
 download()
 all_candidates=[json.loads(x) for x in CANDIDATES.open(encoding='utf-8')]
 grouped={}
 for candidate in all_candidates:
  key=str(candidate.get('cluster_id') or candidate.get('cl_opinion_id'))
  current=grouped.get(key)
  if current is None or len(candidate.get('text') or '')>len(current.get('text') or ''):
   grouped[key]=candidate
 candidates=[]
 for key,chosen in grouped.items():
  chosen=dict(chosen);chosen['source_opinion_ids']=sorted({str(x.get('cl_opinion_id')) for x in all_candidates if str(x.get('cluster_id') or x.get('cl_opinion_id'))==key})
  candidates.append(chosen)
 wanted={str(x['cluster_id']) for x in candidates if x.get('cluster_id')}
 found=defaultdict(list)
 with bz2.open(TABLE,'rt',encoding='utf-8',errors='replace',newline='') as f:
  reader=csv.DictReader(f)
  required={'id','volume','reporter','page','type','cluster_id'}
  if not required.issubset(set(reader.fieldnames or [])):raise RuntimeError(f'unexpected columns: {reader.fieldnames}')
  for row in reader:
   cid=str(row.get('cluster_id') or '').strip()
   if cid not in wanted:continue
   volume=(row.get('volume') or '').strip(); reporter=(row.get('reporter') or '').strip(); page=(row.get('page') or '').strip()
   if volume and reporter and page:found[cid].append({'citation_id':row.get('id'),'volume':volume,'reporter':reporter,'page':page,'type':row.get('type'),'citation':f'{volume} {reporter} {page}'})
 table_sha=digest(TABLE)
 tmp=CROSSWALK.with_suffix('.jsonl.part'); verified_tmp=VERIFIED.with_suffix('.jsonl.part'); quarantine_tmp=QUARANTINE.with_suffix('.jsonl.part'); counts={'extracted_majority_candidates':len(all_candidates),'unique_clusters_after_revision_dedup':len(candidates),'cluster_ids_with_reporter_citations':0,'candidates_quarantined_no_citation':0,'verified_originals':0,'citations':0}
 with tmp.open('w',encoding='utf-8',newline='\n') as xf,verified_tmp.open('w',encoding='utf-8',newline='\n') as vf,quarantine_tmp.open('w',encoding='utf-8',newline='\n') as qf:
  for item in candidates:
   citations=found.get(str(item.get('cluster_id')),[])
   citations.sort(key=lambda x:(x.get('type')!='official',x.get('type')!='neutral',x.get('type')!='unofficial',x['citation']))
   record={'cl_opinion_id':item['cl_opinion_id'],'cluster_id':item['cluster_id'],'court_id':item['court_id'],'effective_date':item['effective_date'],'source_opinion_citation':item.get('citation'),'cluster_reporter_citations':citations,'citation_source':TABLE_URL,'citation_snapshot':'2026-09-30','citation_table_sha256':table_sha,'citation_source_license':'CourtListener public bulk data; Free Law Project states bulk files are free of known copyright restrictions','citation_source_license_url':'https://wiki.free.law/c/courtlistener/help/api/bulk-data/bulk-legal-data','copyright_policy_url':'https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies','citation_status':'verified_in_CourtListener_public_bulk_citations_table' if citations else 'quarantined_no_verified_reporter_citation'}
   xf.write(json.dumps(record,ensure_ascii=False)+'\n')
   if citations:
    counts['cluster_ids_with_reporter_citations']+=1;counts['citations']+=len(citations)
    out=dict(item);out['verified_citation']=citations[0]['citation'];out['citation_id']=citations[0]['citation_id'];out['all_verified_citations']=citations;out['citation_status']=record['citation_status'];out['status']='verified_citation_unreviewed_majority_text';out['subsequent_treatment']='unknown_not_checked';out['holding_retrieval_eligible']=False;out['citation_source']=TABLE_URL;out['citation_snapshot']='2026-09-30';out['citation_table_sha256']=table_sha;out['citation_source_license']=record['citation_source_license'];out['citation_source_license_url']=record['citation_source_license_url'];out['copyright_policy_url']=record['copyright_policy_url'];vf.write(json.dumps(out,ensure_ascii=False)+'\n');counts['verified_originals']+=1
   else:counts['candidates_quarantined_no_citation']+=1;qf.write(json.dumps(item,ensure_ascii=False)+'\n')
 tmp.replace(CROSSWALK);verified_tmp.replace(VERIFIED);quarantine_tmp.replace(QUARANTINE)
 manifest={'source_url':TABLE_URL,'source_sha256':table_sha,'source_size':TABLE.stat().st_size,'citation_source_license':'CourtListener public bulk data; Free Law Project states bulk files are free of known copyright restrictions','citation_source_license_url':'https://wiki.free.law/c/courtlistener/help/api/bulk-data/bulk-legal-data','copyright_policy_url':'https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies','citation_fields':'CourtListener citations bulk table: id, volume, reporter, page, type, cluster_id','candidate_source':str(CANDIDATES),'crosswalk':str(CROSSWALK),'verified_majority_originals':str(VERIFIED),'quarantine':str(QUARANTINE),'counts':counts,'rules':'exact cluster_id crosswalk; no citation inferred from body authorities; unverified citations quarantined; no subsequent-treatment claim','updated_at':datetime.now(timezone.utc).isoformat()}
 (ROOT/'nycoa-citation-crosswalk.manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');print(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
