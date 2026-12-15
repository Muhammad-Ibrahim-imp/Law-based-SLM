# New York provision identity and child-safety scope review

Snapshot checked: 2026-12-09. This is a source and identity audit. It does not determine whether a provision is good law, reconcile codified variants into one text, or change retrieval defaults.

## Staged child-safety supplement

An isolated 11-row supplement is available at [`child_safety_support_supplement.jsonl`](../../data/legal_corpus/pending_official/statute_expansion/stage/ny/child_safety_support_supplement.jsonl), built by [`build_ny_child_safety_support_supplement.py`](build_ny_child_safety_support_supplement.py). It contains SOS §384-b and every section in Article 11, §§488–497. The JSON manifest records hashes, source snapshot, page revision dates, and applicability notes.

The official Article 11 TOC enumerates §§488–497 under “Protection of People With Special Needs”; all ten were found in the local complete SOS PDF and emitted as separate rows. The per-section pages show these displayed “most recent revision” dates: §488 2026-06-12; §489 2014-09-22; §490 2021-04-09; §491 2023-09-29; §§492–497 2014-09-22. These are source-page revision labels, not effective dates. The full-law PDF snapshot is `data/legal_corpus/pending_official/statute_expansion/raw/NY/SOS.pdf`, SHA-256 `2aafe13d887e8f6d7d914191628d951f072b62baa0e2b6f6fcc4492972d05805`, official download [SOS full-law PDF](https://legislation.nysenate.gov/pdf/laws/SOS?full=true). The per-section source routes are linked in the generated rows.

The separate canonical reader candidate has 52 chunks from those 11 parents at [`child_safety_support_2b/reader_chunks.jsonl`](../../data/legal_corpus/pending_official/statute_expansion/stage/ny/child_safety_support_2b/reader_chunks.jsonl), SHA-256 `bb83a4aff0b82390a3537f80d70aa103216fbba4487520c9b081fb72a43b19d0`. It uses the pinned `results/qwen-demo/tokenizer.json` (SHA-256 `5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42`), preserves PDF-parser paragraph/subsection blocks, repeats each section heading, records parent IDs, jurisdiction, court_or_level, licence, source/hash, and version/effective-date basis, and stays within 131–600 tokenizer tokens per chunk. Each row is marked `version_verified_from=2026-12-09`, so the corrected eligibility filter excludes these rows before that source capture date. It is staged independently and has not been merged into the frozen candidate.

The corrected standalone FTS5 diagnostic is [`fts5_ny_sos_supplement_2b.json`](fts5_ny_sos_supplement_2b.json). It scores the 7,497-row `expansion-rules` parent and parent plus the supplement as of 2026-12-09. Baseline and supplemented recall@5 both equal 0.560 overall (family 0.530, criminal 0.590, statutes 0.5234375); all group deltas are zero. The supplement appeared in five top-five positions across five queries (three §384-b and two §488 chunk hits), none with one of those provisions as a gold citation. This is a lexical retrieval diagnostic, not SearchService/Qdrant performance; the status/effective-date limitation still applies.

A second inactive assembled artifact adds these 52 reader chunks after the frozen 7,871-row chart candidate: [`parent_plus_chart_and_ny_sos_2b.jsonl`](../../data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b/parent_plus_chart_and_ny_sos_2b.jsonl), 7,923 rows, SHA-256 `976a318bbc60c2176d96253dccf686d5fc635c449234970104178177ce229299`. The chart input remains separate and byte-for-byte unchanged (SHA-256 `84ad33af0eaf335a24d92b72ebbef1df2d804c674938e870f093127996023b29`). Its paired FTS5 report is [`fts5_chart_plus_ny_sos_2b.json`](fts5_chart_plus_ny_sos_2b.json), as of 2026-12-09. Chart-only overall recall@5 is 0.555; assembled candidate is 0.550 (family 0.510 unchanged, criminal 0.600 to 0.590, statutes 0.5234375 to 0.515625). Five supplement hits enter the top five. Query ny-exp-105 (“Can mental illness excuse responsibility for a crime in New York?”) drops from recall 1 to 0: SOS §488 ranks first and displaces the gold Penal Law §40.15 from rank five. This is lexical noise and a measured regression; keep the assembled candidate inactive. The full per-query before/after hit lists are preserved in the report.

Article 11 is specifically framed for facilities/provider agencies and people receiving covered services. Its definitions include physical and sexual abuse, psychological abuse, improper restraint/aversive conditioning, neglect, and reportable incidents; the rest of the article covers applicability, provider incident management, mandated reporting, register/finding procedures, appeals, confidentiality, and immunity. Keep that scope visible in downstream retrieval: these sections do not establish general rules for all child-abuse cases. Status remains `unknown`, effective date remains unresolved, and no good-law claim is made.

SOS §384-b is separately staged because it directly governs court commitment, modification, and restoration of parental rights for destitute or dependent children. Its official page identifies it as SOS Article 6, Title 1 and displays revision from 2024-09-06. It is not a general termination-of-parental-rights substitute; the statutory predicates and court process apply.

## Existing paternity and support coverage outside §111

These provisions were already selected in the larger NY stage; the new supplement does not duplicate them.

| Section | Direct subject | Existing staged ID | Treatment |
|---|---|---|---|
| SOS §101 | Liability of relatives to support, including parental support for children under 21 | `SOS/101` | Retain existing row |
| SOS §101-a | Proceedings to compel support by persons liable for support | `SOS/101-a` | Retain existing row |
| SOS §103 | Seizure of property of persons liable for support | `SOS/103` | Retain existing row |
| SOS §104 | Recovery when a person liable for support is found to have property | `SOS/104` | Retain existing row |
| SOS §110-a | Legal services to enforce support, recover public-assistance costs, and establish paternity; includes locating absent parents/fathers | `SOS/110-a` | Retain existing row |

Article 6’s official contents page confirms its child-welfare titles, including child protective services; the existing SOS stage already includes §§411–428 (including mandated reporting/investigation, central-register, disclosure, and child-protection procedures). SOS §§111 and 111-a through 111-v, 111-y, and 111-z are also already present for child-support administration/enforcement. Within SOS, the enumerated non-§111 support sections above are the direct support/paternity provisions surfaced by the selected stage. This is a scoped review, not a claim that every cross-reference elsewhere in SOS or other NY codes was inventoried as a support authority. The VAT candidate remains the criminally targeted Article 31 scope: sections 1192–1199 and lettered sections present in the official full-law PDF; it is not a full VTL corpus.

## Duplicate-number identity crosswalk

The Senate pages and captured source text establish separate provision identities by heading and body. Numeric citation alone is ambiguous for these collisions; keep the source URL, heading/title, and exact content hash with each row. A `*2` route is a source-navigation disambiguator, not a replacement statutory citation.

| Numeric citation / identified provision | Existing chunk ID | Exact body SHA-256 | Official source route | Displayed source revision | Effective date evidence / limit |
|---|---|---|---|---|---|
| PEN §260.31 — “Vulnerable elderly persons; definitions” | `90ec1e5e19ad45b0f76b8d8c89173fe5608e1c23ef6d1fd1c54c8c0d7b05a810` | `2a4afd792180f7f8c3a2bfbc23fbd56bdc7e96712128c0b0c76aae1a38dbd9df` | [PEN/260.31](https://www.nysenate.gov/legislation/laws/PEN/260.31) | 2014-09-22 | Original/amending effective date not established from the captured current page; preserve as its own heading/body identity. Senate source page notes there are two §260.31s. |
| PEN §260.31*2 — “Misrepresentation by a child day care provider” (text prints §260.31) | `12772e2ba46467624ad1597d957fba3358f527544be96532e65d99c2548c60bb` | `62f89afd52734c9492cc3a4e8979cfcfb4fb0a92558e995e5f2d74b68f653d90` | [PEN/260.31*2](https://www.nysenate.gov/legislation/laws/PEN/260.31%2A2) | 2014-09-22 | Senate S3895 enacted chapter 117 in 2010 and provides for the renumbering/effective timing; the Senate page identifies this as a separate printed §260.31. Do not collapse based on the printed number. |
| CPL §380.95 — teacher conviction reporting (Education Law §305(7-a)) | `d4c680ffa63c78764a30f210f646740877250ecc473ea52822ceb5feee794dac` | `6f4a26e1f8f279fab7d281c23b1a17f365b8b9974f25491996f29ba7aaee70ec` | [CPL/380.95](https://www.nysenate.gov/legislation/laws/CPL/380.95) | 2014-09-22 | Effective date not resolved from the current page. The official Article 380 TOC separately lists §380.95 and §380.95*2. |
| CPL §380.95*2 — school administrator/supervisor conviction reporting (Education Law §305(7-b)); text prints §380.95 | `7d7a0df925fad4213bcc291f7e5953ba4e0a279b3028f146db9778941f1103b7` | `96acc3855fd32d47aa5f53fdf841459c6dabd5cbeac46b9aa923f8b1404eca28` | [CPL/380.95*2](https://www.nysenate.gov/legislation/laws/CPL/380.95%2A2) | 2014-09-22 | Effective date not resolved from the current page. The Senate Article 380 TOC lists it as a distinct entry from §380.95. |
| PEN §155.42 — retail-goods aggregation variant | `72b29f65bd5d0217154d48716378c490324fdbbec9da4b13e23b5351d3647249` | `6c83427a719e30cb923ed4cf71c6bb03c268ce7092a2b58db7dc28d6aaa620a4` | [PEN/155.42](https://www.nysenate.gov/legislation/laws/PEN/155.42) | 2024-07-26 | NY Courts’ current jury instruction says “Committed on or after July 19, 2024”; this is the effective threshold used for the retail-goods provision. The Senate page warns separately amended text cannot be put together. |
| PEN §155.42 — deed-theft variant | `e256917bf106e0be0c281cc02aac170914bb6b7686c39aaa43cb1b8e7503fa6b` | `2823d80bb35c1e57beab1ce48f413a4cd0a54038eb47a286ba0060d24e6c81e1` | [PEN/155.42 (same Senate section page)](https://www.nysenate.gov/legislation/laws/PEN/155.42) | 2024-07-26 | NY Courts’ deed-theft jury instruction also identifies offenses committed on/after July 19, 2024. The variant traces to 2024 Laws ch. 56, Part O; the Senate’s enacted Part O text provides an effective-date clause. Preserve as a separate enactment/body record. |

For §260.31, the official article and section pages expose both entries/headings, and the Senate S3895 record provides the 2010 renumbering history for the child-daycare provision. For CPL §380.95, the Article 380 TOC enumerates the two provisions and their body texts address different classes of school employees. Their displayed page dates happen to match; that does not prove identical enactment history or effective dates. For §155.42, the retail/deed variants are separately retained because the official page expressly labels them separately amended and not combinable. Their exact applicability to an incident depends on the enactment-specific statutory text and date; no supersession mapping is justified here.

## Application limits

- Do not infer an effective date from the NY Senate “revision from” display.
- Do not merge same-number rows or use a section-only key for the six identities above. Store the provided heading/title and content hash; use the `*2` route where applicable for source provenance.
- No source in this audit established present-day `good_law` status for these NY rows. The captured full-law PDF and Open Legislation per-section page are current-source snapshots, but the available collector lacks NY `activeDate`/historical status metadata.
- The stage is a candidate supplement, not a serving snapshot. Parent chunking, exact source/version review, and merge decisions remain downstream.

## Primary source links

- [NY Senate Social Services Law Article 11 TOC](https://www.nysenate.gov/legislation/laws/SOS/A11)
- [NY Senate Social Services Law Article 6 TOC](https://www.nysenate.gov/legislation/laws/SOS/A6)
- [NY Senate Social Services Law §384-b](https://www.nysenate.gov/legislation/laws/SOS/384-B)
- [NY Senate Social Services Law §110-a](https://www.nysenate.gov/legislation/laws/SOS/110-A)
- [NY Senate Criminal Procedure Law Article 380 TOC](https://www.nysenate.gov/legislation/laws/CPL/A380)
- [NY Senate 2010 bill S3895 / chapter 117 history](https://www.nysenate.gov/legislation/bills/2009/S3895/amendment/original)
- [NY Courts retail-goods jury instruction](https://www.nycourts.gov/judges/cji/2-PenalLaw/155/155.30%2812%29%2C155.35%283%29%2C155.40%283%29%2C155.42.pdf)
- [NY Courts deed-theft jury instruction](https://nycourts.gov/judges/cji/2-PenalLaw/155/155.42%282%29.Deed%20_Theft.pdf)
- [NY Senate 2024 enacted bill A8806-C (Part O)](https://assembly.ny.gov/2024budget/bills2024/enacted/A8806c.pdf)
