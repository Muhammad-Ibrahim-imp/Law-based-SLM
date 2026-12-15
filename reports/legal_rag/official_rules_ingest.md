# Official rules and evidence ingestion audit

Snapshot date: 2026-12-05. The shared corpus contains 4,231 chunks. All chunk IDs and content hashes are unique, and every referenced raw snapshot hash verifies.

## Federal rules and evidence

| Source | Chunks | Currency and scope |
|---|---:|---|
| [Federal Rules of Criminal Procedure](https://www.uscourts.gov/forms-rules/current-rules-practice-procedure/federal-rules-criminal-procedure) | 73 | Official 2025 pamphlet; last amended 2023. |
| [Federal Rules of Civil Procedure](https://www.uscourts.gov/forms-rules/current-rules-practice-procedure/federal-rules-civil-procedure) | 95 | Official 2025 pamphlet, including Rule 1. No 2026 amendments; Rules 7.1, 26, 41, 45 and 81 amendments are scheduled for Dec. 1, 2027. |
| [Federal Rules of Evidence](https://www.uscourts.gov/forms-rules/current-rules-practice-procedure/federal-rules-evidence) | 68 | Official 2025 pamphlet; stale Rule 801 omitted. |
| [Full Federal Rule of Evidence 801](https://uscode.house.gov/us/usc/t28a/courtRules/Evid/aVIII/rule801/) | 1 | Full rule, reconciled with the Supreme Court's [2026 amendment order](https://www.supremecourt.gov/orders/courtorders/frev26_da3i.pdf), effective Dec. 1, 2026; transmitted as [H. Doc. 119-151](https://www.govinfo.gov/app/details/CDOC-119hdoc151). |
| [Federal Rules of Appellate Procedure](https://www.govinfo.gov/content/pkg/CPRT-119HPRT61919/pdf/CPRT-119HPRT61919.pdf) | 52 | Readable official GovInfo Committee Print No. 2, current through Dec. 1, 2025, including the 2025 amendments to Rules 6 and 39. |
| [Supreme Court Appellate Form 4 amendment order](https://www.supremecourt.gov/orders/courtorders/frap26_1b8e.pdf) | 1 | Full amended Form 4, effective Dec. 1, 2026; the appellate rule pamphlet predates this form. |

Federal rules coverage totals 290 chunks. The text is scoped to procedural rules and forms; it excludes advisory committee notes. The 2026 Supreme Court order includes the full Form 4 amendment (H. Doc. 119-147). Amendments to Appellate Rules 29 and 32 and the Appendix of Length Limits are scheduled for Dec. 1, 2027 and are not represented as current rules. Federal rules apply in federal courts and do not replace state rules.

## Federal statutes

The [OLRC release point 119-149](https://uscode.house.gov/download/releasepoints/us/pl/119/149/) supplies 1,397 Title 18 sections. Fourteen additional family-law sections were ingested: 28 U.S.C. §§ 1738A–1738B (2), 42 U.S.C. § 654 (1), and 22 U.S.C. §§ 9001–9011 (11). Coverage is selective, not full-title coverage. Thirty-four Title 18 XML elements were omitted (32 lacked the expected section identifier; 2 had under 30 characters of text).

## New York rules and evidence

The standalone package [ny-rules/chunks.jsonl](../../data/legal_corpus/ny-rules/chunks.jsonl) contains 105 NY rules rows: 29 from Part 200 and 76 from Part 205. It includes 28 new Part 200 rows and 74 new Part 205 rows plus the three preserved sections §§ 200.9-a, 205.19, and 205.43. Part 200's 39-heading inventory does not display §§ 200.17–200.19; § 200.25 is quarantined for an unresolved `1..20` CPL citation; reserved entries are inventory only. Section 200.26's damaged citations were repaired against the official signed order, while § 200.23's page spellings remain verbatim. Part 205's 88 headings include 10 reserved and 2 repealed sections; its 76 operative sections are represented.

Effective-date evidence is kept separate from action dates. AO/220/22 and the court's adopted-measure history establish § 205.19 effective Sep. 28, 2022; the Oct. 26 Register date is later publication. The signed AO/295/25 and NYS Register establish § 200.9-a effective Jan. 5, 2026, though the amendments index lists Jan. 6. § 205.43 is effective Jan. 5, 2026. Other dates remain null where primary records give only action dates. Part 202 matrimonial rules and the Guide to New York Evidence remain uncollected. See [the Part 200/205 acquisition audit](ny_rules_acquisition.md) for exact gaps and capture caveats.

Both court-part snapshots are extracted text from the current official rendered pages, not raw HTML/PDF. Direct requests met the official site's Cloudflare JavaScript/cookie challenge; no challenge bypass was attempted. Bulk reuse and robots terms remain unconfirmed. NY CPLR Article 45 is separately collected from the Senate's official full-law PDF endpoint (56 chunks) with reuse/robots caveats recorded in its manifest.

## Snapshot integrity

Final shared corpus: 4,231 chunks — 2,530 NY and 1,701 federal (1,411 federal statutes and 290 federal rules). The NY rules package has 105 rows, each with a package-local snapshot path and manifest. Original statute PDFs and captured rule text snapshots are retained with hashes. All chunk content hashes and referenced raw snapshot SHA-256 values verify.
