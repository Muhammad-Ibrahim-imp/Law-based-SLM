# New York source fallback and staged CPLR Article 45

## Staged statutory evidence

The NY Senate full-law PDF endpoint for the Civil Practice Law & Rules (law code `CVP`) was reachable even though the New York Courts pages returned a Cloudflare challenge. I acquired the official PDF and ran it through the existing `ny-openleg-pdf-sections` adapter. The adapter now recognizes `Rule ####` headings inside CVP Article 45 as section headings; the article's PDF uses that form for many entries while using `§` for others. It avoids converting the table-of-contents entries before the article's first statutory section.

Article 45 is staged separately and has not been merged into `chunks.jsonl`:

- PDF: [CVP.pdf](../../data/legal_corpus/ny-source/pending/CVP.pdf)
- Sidecar provenance: [CVP_source_manifest.json](../../data/legal_corpus/ny-source/pending/CVP_source_manifest.json)
- Parsed article: [CVP_article45.jsonl](../../data/legal_corpus/ny-source/pending/CVP_article45.jsonl)
- Official Article 45 index: [NY Senate Open Legislation — CVP Article 45](https://www.nysenate.gov/legislation/laws/CVP/A45)
- Official full-law PDF: [CVP?full=true](https://legislation.nysenate.gov/pdf/laws/CVP?full=true)

The stage contains 56 statutory sections: 4501–4534 and 4536–4551, including lettered provisions. The official Article 45 index reports the same ranges. The law is classified as a statute, not a court rule. Status and effective dates remain unknown in the staged rows because the anonymous API does not expose `activeDate`; the full-law PDF is a retrieval-time snapshot. The manifest records the exact PDF hash, retrieval time, reuse terms, and unverified robots status.

## Already held in the merged NY corpus

- Criminal Procedure Law Article 60 (`CPL`, not CPLR): 22 sections, `CPL/60.10` through `CPL/60.76` with statutory gaps. These include the existing criminal evidence provisions and are separate from Civil Practice Law and Rules Article 45.
- Family Court Act: 701 extracted sections. Existing procedural material includes 119 sections in Article 3 (sections 301–385), 68 in Article 7 (sections 711–784), and 94 in Article 10 (sections 1011–1119), plus sections from the other held FCA articles. These are extracted coverage counts, not a completeness certification.

## Source fallback finding

The official NY Courts pages for 22 NYCRR Parts 205 and 202, and its Guide to New York Evidence, were challenged by Cloudflare during the alternate source check. The legislature's CVP PDF is an official statutory source for Article 45 only; it does not replace those court-rule sources or turn the Evidence Guide into binding law.
