from __future__ import annotations
import hashlib, json, re
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
PDF = ROOT / 'raw' / 'USSG-2026-GLMFull.pdf'
OUT_PAGES = ROOT / 'ussg_full_manual_pages.jsonl'
OUT_SECTIONS = ROOT / 'ussg_guideline_sections.jsonl'
OUT_INDEX = ROOT / 'ussg_page_section_inventory.json'
PDF_REL = 'raw/USSG-2026-GLMFull.pdf'
PDF_HASH = hashlib.sha256(PDF.read_bytes()).hexdigest()
URL = 'https://www.ussc.gov/sites/default/files/pdf/guidelines-manual/2026/GLMFull.pdf'
VERSION = '2026-11-01'

reader = PdfReader(str(PDF))
all_pages=[]
page_rows=[]
for i,p in enumerate(reader.pages, 1):
    extracted=(p.extract_text() or '').replace('\x00','').strip()
    quarantined=not bool(extracted)
    txt=extracted or f'[No extractable text from official PDF page {i}; preserved in the raw source PDF.]'
    printed_match=re.search(r'(?:║|\|)\s*([ivxlcdm]+|\d{1,3})\s*(?:\n|$)', txt, re.I)
    printed=printed_match.group(1) if printed_match else None
    refs=list(dict.fromkeys(re.findall(r'(?m)^§\s*([1-8][A-Z]\d+(?:\.\d+)*)\s*$', txt)))
    headings=re.findall(r'(?m)^§\s*([1-8][A-Z]\d+(?:\.\d+)*)\.\s+(.+?)\s*$', txt)
    phash=hashlib.sha256(txt.encode('utf-8')).hexdigest()
    row={
      'chunk_id':hashlib.sha256(f'USSG2026|PDFPAGE|{i}|{PDF_HASH}'.encode()).hexdigest(),
      'state':'federal','domain':'criminal','layer':'rules','authority_level':'federal guideline manual',
      'citation':f'USSG 2026 Guidelines Manual, PDF p. {i}'+(f' (printed p. {printed})' if printed else ''),
      'source_url':URL,'source_name':'U.S. Sentencing Commission — 2026 Guidelines Manual (complete PDF)',
      'retrieved_at':'2026-12-08T00:00:00+00:00','effective_date':VERSION,'status':'unknown',
      'status_basis':('Blank/unextractable page quarantined; original page is preserved in the complete PDF.' if quarantined else 'Complete official 2026 Guidelines Manual; page-level extraction is provided for reference and must be read with the captured original PDF.'),
      'text':txt,'token_count':len(re.findall(r'\S+',txt)),'token_count_method':'whitespace_delimited','quarantined':quarantined,
      'content_hash':phash,'cited_statutes':[],'source_version':'Effective November 1, 2026',
      'section_id':f'USSG2026/PDF/{i:03d}','scope_tag':'page_quarantined' if quarantined else 'manual_page','doc_type':'guideline_manual_page',
      'version_date':VERSION,'license':'U.S. federal government work; public domain under 17 U.S.C. §§101, 105; no express USSC site license located.',
      'raw_snapshot':PDF_REL,'raw_hash':PDF_HASH,
    }
    page_rows.append(row)
    all_pages.append(txt)
    print(f'Extracted page {i}/{len(reader.pages)}', flush=True)
OUT_PAGES.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in page_rows),encoding='utf-8')

# Stitch pages in source order; identify section headings from PDF typography and page footers.
stitched=''
page_starts=[]
for i,t in enumerate(all_pages,1):
    marker=f"\n\n[[PDF_PAGE {i}]]\n"
    page_starts.append(len(stitched)+len(marker))
    stitched += marker+t
heading_pattern=re.compile(r'(?m)^§\s*([1-8][A-Z]\d+(?:\.\d+)*)\.\s*(.*?)(?=(?:\n[ \t]*){2,})',re.S)
headings=[]
for page_i,(txt,absolute_start) in enumerate(zip(all_pages,page_starts),1):
    for match in heading_pattern.finditer(txt):
        prefix=txt[:match.start()].rstrip()
        last_line=prefix.splitlines()[-1] if prefix else ''
        blank_boundary=bool(re.search(r'(?:\n[ \t]*){3,}$',txt[:match.start()]))
        if '║' not in last_line and '|' not in last_line and not blank_boundary:
            continue
        title=' '.join(match.group(2).split())
        if title:
            headings.append((absolute_start+match.start(),page_i,match.group(1),title))
headings.sort()
if len({h[2] for h in headings}) != len(headings):
    raise ValueError('duplicate USSG section heading; inspect extraction before staging')
sections=[]
for n,(pos,page,num,title) in enumerate(headings):
    body=stitched[pos:headings[n+1][0] if n+1<len(headings) else len(stitched)].strip()
    sections.append({
      'chunk_id':hashlib.sha256(f'USSG2026|SECTION|{num}|{PDF_HASH}'.encode()).hexdigest(),
      'state':'federal','domain':'criminal','layer':'rules','authority_level':'federal guideline',
      'citation':f'USSG §{num}','source_url':URL,'source_name':'U.S. Sentencing Commission — 2026 Guidelines Manual',
      'retrieved_at':'2026-12-08T00:00:00+00:00','effective_date':VERSION,'status':'unknown',
      'status_basis':'Official 2026 manual section; consult applicable statutes and controlling law for application.',
      'text':body,'token_count':len(re.findall(r'\S+',body)),'token_count_method':'whitespace_delimited',
      'content_hash':hashlib.sha256(body.encode('utf-8')).hexdigest(),'cited_statutes':[],
      'source_version':'Effective November 1, 2026','section_id':f'USSG2026/{num}',
      'scope_tag':'guideline_section','doc_type':'guideline_section','version_date':VERSION,
      'license':'U.S. federal government work; public domain under 17 U.S.C. §§101, 105; no express USSC site license located.',
      'raw_snapshot':PDF_REL,'raw_hash':PDF_HASH,'pdf_page_start':page,'section_title':title,
    })
OUT_SECTIONS.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in sections),encoding='utf-8')
inventory=[]
for i,(txt,row) in enumerate(zip(all_pages,page_rows),1):
    pm=re.search(r'printed p\. ([^)]+)',row['citation'])
    inventory.append({'pdf_page':i,'printed_page':pm.group(1) if pm else None,
      'page_section_header':re.match(r'^§[^\n]+',txt).group(0) if re.match(r'^§[^\n]+',txt) else None,
      'section_headings':[(num,title) for pos,page,num,title in headings if page==i],
      'token_count':row['token_count'],'text_sha256':row['content_hash'],'quarantined':row.get('quarantined',False)})
OUT_INDEX.write_text(json.dumps({'source_url':URL,'source_pdf':PDF_REL,'source_sha256':PDF_HASH,
  'version_date':VERSION,'pdf_page_count':len(all_pages),'section_heading_count':len(sections),
  'pages':inventory,'section_index':[{'citation':r['citation'],'title':r['section_title'],
  'pdf_page_start':r['pdf_page_start'],'chunk_id':r['chunk_id']} for r in sections],
  'toc_pdf_pages':[3,4,5,6,7,8]},ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Wrote {len(page_rows)} pages, {len(sections)} guideline sections, {PDF_HASH}')
