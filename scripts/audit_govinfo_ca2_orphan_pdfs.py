"""Reclassify raw GovInfo PDFs that lack rows after the strict tagger refresh."""
from __future__ import annotations
import hashlib,json,logging,re
from collections import Counter
from datetime import datetime,timezone
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader
from scripts.collect_courtlistener_bulk_opinions import classify_domain

ROOT=Path('production-data/courtlistener-opinions-stage/govinfo-ca2')
INVENTORY=Path('production-data/courtlistener-opinions-stage/govinfo-ca2-sitemap-inventory.jsonl')
OUTPUT=ROOT/'family-criminal-opinions.jsonl'
OUT=ROOT/'orphan-reclassification-positive.jsonl'
AUDIT=ROOT/'orphan-reclassification-audit.json'
DETAIL=ROOT/'orphan-pdf-audit.jsonl'
logging.getLogger('pypdf').setLevel(logging.ERROR)

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 rows=[json.loads(x) for x in OUTPUT.open(encoding='utf-8') if x.strip()]
 current={r['package_id'] for r in rows}; inv={json.loads(x)['package_id']:json.loads(x) for x in INVENTORY.open(encoding='utf-8') if x.strip()}
 pdfs=sorted((ROOT/'raw-pdf').glob('*-0.pdf')); orphan=[p for p in pdfs if p.name[:-6] not in current]
 positives=[]; audit_rows=[]; domains=Counter(); errors=[]; examined=0; no_domain=0
 for p in orphan:
  pid=p.name[:-6]; data=p.read_bytes()
  try:
   reader=PdfReader(BytesIO(data),strict=False)
   body='\n'.join(page.extract_text() or '' for page in reader.pages).strip()
   domain,evidence=classify_domain('', '', body); examined+=1
   if not domain:no_domain+=1
   audit_rows.append({'package_id':pid,'raw_pdf_path':str(p),'pdf_sha256':sha(data),'extracted_text_sha256':sha(body.encode()),'page_count':len(reader.pages),'classification':domain or 'no_current_family_criminal_tag','basis':evidence})
   if not domain:continue
   buckets=['criminal','family'] if domain=='both' else [domain]
   for b in buckets:domains[b]+=1
   item=inv.get(pid,{})
   positives.append({'package_id':pid,'title':str(reader.metadata.title or '') if reader.metadata else '', 'date':'','date_basis':'decision date not recovered from original row; sitemap year is docket-year only','court_id':'ca2','court_name':'United States Court of Appeals for the Second Circuit','source':'GovInfo USCOURTS','source_snapshot':'2026-12-09 package sitemap inventory','mods_url':f'https://www.govinfo.gov/metadata/pkg/{pid}/mods.xml','pdf_url':f'https://www.govinfo.gov/content/pkg/{pid}/pdf/{pid}-0.pdf','pdf_sha256':sha(data),'raw_pdf_path':str(p),'body_sha256':sha(body.encode()),'domains':['criminal','family'] if domain=='both' else [domain],'basis':evidence,'body':body,'review_status':'unreviewed_orphan_reclassification_positive','holding_retrieval_eligible':False,'subsequent_treatment':'unverified','sitemap_year':item.get('year'),'source_license':'U.S. Government work; 17 U.S.C. §105(a) bars U.S. copyright in works prepared by federal officers or employees within official duties','rights_status':'Public-domain basis documented for court-authored opinion text; GPO warns government publications may contain third-party material','rights_basis_url':'https://uscode.house.gov/us/usc/t17/s105/','source_policy_url':'https://www.govinfo.gov/about/policies','source_content_scope':'Single GovInfo -0 opinion PDF granule; editorial descriptions and separate docket filings excluded','third_party_material_note':'Separate attachments excluded; quotations/citations in judicial opinion retained'})
  except Exception as exc:
   error=f'{type(exc).__name__}: {exc}';errors.append({'package_id':pid,'error':error});audit_rows.append({'package_id':pid,'raw_pdf_path':str(p),'pdf_sha256':sha(data),'classification':'parse_error','error':error})
 tmp=OUT.with_suffix('.jsonl.part');tmp.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in positives),encoding='utf-8');tmp.replace(OUT)
 DETAIL.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in audit_rows),encoding='utf-8')
 report={'raw_pdf_files':len(pdfs),'tagged_jsonl_packages':len(current),'orphan_raw_pdfs':len(orphan),'orphans_examined':examined,'orphans_still_domain_qualified':len(positives),'orphans_no_current_tag':no_domain,'positive_domain_buckets':dict(domains),'parse_errors':errors,'positive_output':str(OUT),'positive_output_sha256':sha(OUT.read_bytes()),'detail_manifest':str(DETAIL),'detail_manifest_sha256':sha(DETAIL.read_bytes()),'action':'positive rows are separate from main JSONL pending metadata/date validation; untagged orphan PDFs retained as raw snapshots','updated_at':datetime.now(timezone.utc).isoformat()}
 AUDIT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
