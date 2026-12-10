"""Build a separate Qwen-tokenized NYCOA 2B reader candidate from verified rows."""
from __future__ import annotations
import hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
from legal_rag.ingest import validate_chunk
from scripts.build_ny_reader_corpus import metadata,split_text

try:
    from tokenizers import Tokenizer
except ModuleNotFoundError:
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.scratch'/'cap-python-deps'))
    from tokenizers import Tokenizer

ROOT=Path('production-data/courtlistener-opinions-stage/docketx-nycoa-recent')
SOURCE=ROOT/'nycoa-verified-majority-texts.jsonl'
OUT=ROOT/'nycoa-reader-2b-qwen-chunks.jsonl'
ORIGINALS=ROOT/'nycoa-majority-text-originals-verified-citation.jsonl'
TOKENIZER_PATH=Path('results/qwen-demo/tokenizer.json')

def sha(b):return hashlib.sha256(b).hexdigest()
def sha_file(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def token_len(text,tok):return len(tok.encode(text,add_special_tokens=False).ids)

def ranges(text,tok):
    cuts=list(split_text(text,tok))
    if not cuts:return []
    sizes=[token_len(text[a:b],tok) for a,b in cuts]
    if len(cuts)==1:return cuts if 300<=sizes[0]<=600 else []
    if sizes[-1]<300:
        combined=sizes[-2]+sizes[-1]
        if combined<=600:
            cuts[-2]=(cuts[-2][0],cuts[-1][1]);cuts.pop()
        else:
            boundary_tokens=300
            encoding=tok.encode(text,add_special_tokens=False)
            boundary=encoding.offsets[len(encoding.offsets)-boundary_tokens][0]
            cuts[-2]=(cuts[-2][0],boundary);cuts[-1]=(boundary,cuts[-1][1])
    if any(not 300<=token_len(text[a:b],tok)<=600 for a,b in cuts):return []
    return cuts

def statutes(text):
    patterns=(r'\b(?:CPL|Criminal Procedure Law)\s+(?:§{1,2}\s*)?[\d.]+(?:\([a-z0-9]+\))*',r'\b(?:Penal Law|Family Court Act|Domestic Relations Law|Vehicle and Traffic Law|Social Services Law|Executive Law)\s+(?:§{1,2}\s*)?[\d.]+(?:\([a-z0-9]+\))*')
    return sorted({m.group(0).strip() for p in patterns for m in re.finditer(p,text,re.I)})

def main():
    tok=Tokenizer.from_file(str(TOKENIZER_PATH));tok.no_truncation();tok.no_padding()
    token_method='tokenizer.json sha256:'+sha(TOKENIZER_PATH.read_bytes())
    raw_snapshot=ROOT/'source/opinions-2026-06-30.jsonl.gz';raw_snapshot_sha=sha_file(raw_snapshot)
    if raw_snapshot_sha!='151eaf5c3af04005938012fd4fdac85c9b08f9eee1061cfb57631c02947e539e':raise ValueError('pinned raw NY shard hash mismatch')
    verified=[json.loads(x) for x in SOURCE.open(encoding='utf-8')]
    chunks=[]; originals=[]; quarantined=[]; sources=set()
    for item in verified:
        text=item.get('text') or ''; cluster=str(item.get('cluster_id') or '')
        raw=dict(item);raw['citation']=item['verified_citation'];raw['source_url']=f"https://www.courtlistener.com/opinion/{cluster}/";raw['licence']=item.get('source_license');raw['authority_level']='New York Court of Appeals';raw['source_snapshot_text_sha256']=item.get('text_sha256');raw['text_source']='CourtListener bulk opinions via DocketX pinned NY shard';raw['reader_corpus']='NYCOA-2B-originals';raw['review_status']='unreviewed_verbatim_majority_section';raw['holding_retrieval_eligible']=False;raw['subsequent_treatment']='unknown_not_checked';raw['raw_snapshot']='source/opinions-2026-06-30.jsonl.gz';raw['raw_hash']='151eaf5c3af04005938012fd4fdac85c9b08f9eee1061cfb57631c02947e539e'; originals.append(raw)
        pieces=ranges(text,tok)
        if not pieces:
            quarantined.append({'cl_opinion_id':item.get('cl_opinion_id'),'cluster_id':cluster,'reason':'no 300-600 token split available','citation':item.get('verified_citation')});continue
        for i,(start,end) in enumerate(pieces,1):
            body=text[start:end]; count=token_len(body,tok)
            if not 300<=count<=600:raise ValueError(f'chunk outside 300-600 token bounds: {count}')
            cite=item['verified_citation']; cluster_url=f"https://www.courtlistener.com/opinion/{cluster}/"
            row={'chunk_id':sha(f"{item['cl_opinion_id']}|{cluster}|{start}|{end}".encode()),'parent_chunk_id':item['chunk_id'],'parent_content_hash':item.get('text_sha256'),'state':'NY','jurisdiction':'NY','domain':item['domain'],'layer':'opinions','doc_type':'opinion','authority_level':'New York Court of Appeals','court_or_level':'New York Court of Appeals','citation':cite,'source_url':cluster_url,'source_name':'CourtListener public bulk data, DocketX NY shard','retrieved_at':datetime.now(timezone.utc).isoformat(),'effective_date':item['effective_date'],'version_date':item['effective_date'],'version_date_basis':'CourtListener opinion decision date','status':'unknown','text':body,'token_count':count,'token_count_method':token_method,'content_hash':sha(body.encode()),'cited_statutes':statutes(body),'cl_opinion_id':item['cl_opinion_id'],'cluster_id':cluster,'opinion_type':item.get('opinion_type'),'opinion_author':item.get('opinion_author'),'citation_id':item.get('citation_id'),'all_verified_citations':item.get('all_verified_citations'),'citation_status':item.get('citation_status'),'citation_source':item.get('citation_source'),'citation_snapshot':item.get('citation_snapshot'),'citation_table_sha256':item.get('citation_table_sha256'),'citation_source_license':item.get('citation_source_license'),'citation_source_license_url':item.get('citation_source_license_url'),'copyright_policy_url':item.get('copyright_policy_url'),'domain_basis':item.get('domain_basis'),'review_status':'unreviewed_verbatim_majority_section','holding_retrieval_eligible':False,'subsequent_treatment':'unknown_not_checked','raw_snapshot':'source/opinions-2026-06-30.jsonl.gz','raw_hash':'151eaf5c3af04005938012fd4fdac85c9b08f9eee1061cfb57631c02947e539e','source_hash':item.get('text_sha256'),'licence':'CourtListener Public Domain Mark 1.0; DocketX package CC0-1.0','raw_original_id':item['chunk_id'],'part':i,'parts':len(pieces),'char_start':start,'char_end':end,'reader_corpus':'NYCOA-2B','source_revision':item.get('source_snapshot'),'source_license':item.get('source_license'),'source_license_url':item.get('source_license_url')}
            row.update(metadata(row,{}))
            required=('doc_type','court_or_level','jurisdiction','licence','version_date','version_date_basis','source_hash','raw_snapshot')
            if any(not row.get(k) for k in required):raise ValueError(f'missing canonical reader metadata: {row.get("chunk_id")}')
            validate_chunk(row);chunks.append(row)
        sources.add(cluster)
    for path,rows in ((OUT,chunks),(ORIGINALS,originals)):
        tmp=path.with_suffix(path.suffix+'.part');tmp.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8');tmp.replace(path)
    summary={'source':str(SOURCE),'source_sha256':sha(SOURCE.read_bytes()),'tokenizer':str(TOKENIZER_PATH),'tokenizer_sha256':sha(TOKENIZER_PATH.read_bytes()),'tokenizer_identity':'local Qwen3.5 text tokenizer from results/qwen-demo pinned by SHA-256','output':str(OUT),'output_sha256':sha(OUT.read_bytes()),'whole_opinion_originals':str(ORIGINALS),'whole_originals_sha256':sha(ORIGINALS.read_bytes()),'raw_snapshot':str(raw_snapshot),'raw_snapshot_sha256':raw_snapshot_sha,'verified_source_clusters':len(sources),'verified_originals':len(originals),'reader_chunks':len(chunks),'quarantined_short_or_unsplittable':quarantined,'min_tokens':min((r['token_count'] for r in chunks),default=0),'max_tokens':max((r['token_count'] for r in chunks),default=0),'counts_by_domain_cases':{d:sum(r['domain']==d for r in originals) for d in ('family','criminal','both')},'counts_by_domain_chunks':{d:sum(r['domain']==d for r in chunks) for d in ('family','criminal','both')},'canonical_metadata_fields':['doc_type','court_or_level','jurisdiction','licence','version_date','version_date_basis','source_hash','raw_snapshot'],'source_license':'CourtListener Public Domain Mark 1.0; DocketX package CC0-1.0','treatment':'unknown_not_checked','review_status':'unreviewed_verbatim_majority_section','updated_at':datetime.now(timezone.utc).isoformat()}
    (ROOT/'nycoa-reader-2b-qwen.manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
