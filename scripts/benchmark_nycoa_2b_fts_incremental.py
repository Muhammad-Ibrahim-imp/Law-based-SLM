"""Compare corrected FTS5 recall for the rules parent vs parent + NYCOA 2B."""
from __future__ import annotations
import hashlib,json,sqlite3,tempfile
from collections import defaultdict
from datetime import date
from pathlib import Path
from legal_rag.evaluate import load_jsonl
import importlib.util

_PATH=Path(__file__).resolve().parents[1]/'experiments/upstream_fts5/score_ny_expansion.py'
_SPEC=importlib.util.spec_from_file_location('nycoa_fts5_baseline',_PATH)
_BASELINE=importlib.util.module_from_spec(_SPEC);_SPEC.loader.exec_module(_BASELINE)
citation_key,eligible,fts_query,section_version_counts=(_BASELINE.citation_key,_BASELINE.eligible,_BASELINE.fts_query,_BASELINE.section_version_counts)

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'data/legal_corpus/expansion-rules/chunks.jsonl'
ADDED=ROOT/'production-data/courtlistener-opinions-stage/docketx-nycoa-recent/nycoa-reader-2b-qwen-chunks.jsonl'
GOLD=ROOT/'evaluation/ny_expansion_200.jsonl'
OUT=ROOT/'production-data/courtlistener-opinions-stage/docketx-nycoa-recent/fts5-incremental-benchmark.json'
AS_OF=date(2026,12,8)

def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def insert(db,rows):
 batch=[]
 for c in rows:
  text=c.get('text','');parts=text.split('\n',1);head=parts[0] if len(parts)>1 else '';body=parts[1] if len(parts)>1 else text
  batch.append((c.get('chunk_id',''),c.get('state',''),c.get('domain',''),c.get('status',''),c.get('version_eligibility',''),c.get('citation',''),head,body))
 db.executemany('INSERT INTO f VALUES (?,?,?,?,?,?,?,?)',batch);db.commit()

def score(db,rows,gold):
 variants=section_version_counts(rows);groups=defaultdict(list);results=[]
 for q in gold:
  query=fts_query(q['query']);found=[]
  if query:
   for (idx,) in db.execute("SELECT rowid FROM f WHERE f MATCH ? AND state IN ('NY','federal') AND domain IN (?, 'both') ORDER BY bm25(f,4.0,2.0,1.0) LIMIT 1000",(query,q['domain'])):
    c=rows[idx-1]
    if eligible(c,AS_OF,variants):found.append(c)
    if len(found)==5:break
  returned=[x.get('citation','') for x in found];targets={citation_key(x) for x in q['gold_citations']}
  value=len(targets.intersection(citation_key(x) for x in returned))/len(targets)
  for g in ('overall',q['domain'],q['doc_type']):groups[g].append(value)
  results.append({'id':q['id'],'returned':returned,'recall_at_5':value})
 return {'scores':{k:{'n':len(v),'recall_at_5':sum(v)/len(v)} for k,v in groups.items()},'results':results}

def main():
 parent=load_jsonl(BASE);added=load_jsonl(ADDED);gold=load_jsonl(GOLD)
 with tempfile.TemporaryDirectory(prefix='nycoa-fts5-') as tmp:
  db=sqlite3.connect(str(Path(tmp)/'incremental.sqlite'))
  db.execute("CREATE VIRTUAL TABLE f USING fts5(chunk_id UNINDEXED,state UNINDEXED,domain UNINDEXED,status UNINDEXED,version_eligibility UNINDEXED,citation,heading,body,tokenize='unicode61')")
  insert(db,parent);base=score(db,parent,gold)
  insert(db,added);combined=score(db,parent+added,gold);db.close()
 report={'method':'corrected standalone SQLite FTS5 OR-term BM25 citation/heading/body weights 4/2/1','parent_path':str(BASE.relative_to(ROOT)),'parent_sha256':digest(BASE),'parent_rows':len(parent),'addition_path':str(ADDED.relative_to(ROOT)),'addition_sha256':digest(ADDED),'addition_rows':len(added),'gold_path':str(GOLD.relative_to(ROOT)),'gold_sha256':digest(GOLD),'gold_rows':len(gold),'as_of':AS_OF.isoformat(),'baseline':base['scores'],'parent_plus_2b':combined['scores'],'delta':{k:combined['scores'].get(k,{}).get('recall_at_5',0)-base['scores'].get(k,{}).get('recall_at_5',0) for k in set(base['scores'])|set(combined['scores'])},'baseline_results':base['results'],'parent_plus_2b_results':combined['results'],'scope':'separate 2B candidate only; does not modify production or Qdrant collections'}
 OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'parent_rows':len(parent),'addition_rows':len(added),'gold_rows':len(gold),'baseline':base['scores'],'parent_plus_2b':combined['scores'],'delta':report['delta']},indent=2))
if __name__=='__main__':main()
