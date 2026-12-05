# New York Part 200 and Part 205 acquisition audit

Audit date: 2026-12-05. The standalone validated rules dataset is `data/legal_corpus/ny-rules/chunks.jsonl` (105 rows). It includes 28 newly acquired Part 200 sections, 74 newly acquired Part 205 sections, and the three preserved sections § 200.9-a, § 205.19, and § 205.43. The row-by-row source inventories and amendment histories are in each part's manifest files.

## Part 200

The official page capture has 39 displayed section headings. The corpus contains 29 operative section records, including the pre-existing § 200.9-a row. The page does not display §§ 200.17–200.19; this does not establish that those sections were repealed or reserved. The page marks §§ 200.28–200.29 and 200.34–200.39 reserved. It displays § 200.27 twice, first as reserved and then with text; the active text is retained and the duplicate reservation is recorded.

Section 200.25 is quarantined and omitted from the corpus because the official page and standalone section page both render the CPL citation as `1..20`; no signed order was found to resolve the apparent defect. Section 200.26's current page capture had corrupted citation glyphs. Its complete subdivisions (a)–(i) were cross-checked against the official signed `200-25_amend.pdf` order and only those damaged references were repaired; the original page capture remains unchanged. Section 200.23 preserves the official page spellings `defendent` and `diposition` verbatim. The official Part 200 page contains no extracted table content.

For § 200.9-a, AO/295/25 and the New York State Register notice both state an effective date of Jan. 5, 2026. The amendments index says Jan. 6, 2026. The corpus follows the signed order and Register notice; the index discrepancy is documented in the source manifests. Other Part 200 dates are recorded only where an official source provides them; the conflicting 200.25/200.26 historical dates remain null.

## Part 205

The official page capture has 88 headings: 76 operative sections, 10 reserved sections, and 2 repealed sections. The 76 operative sections are all represented: 74 new rows plus the preserved §§ 205.19 and 205.43 rows. Reserved sections are §§ 205.45–205.47, 205.68–205.69, and 205.75–205.79. Repealed sections are §§ 205.63 and 205.84.

The preserved § 205.19 row retains its standalone text capture; the full-part capture differs at the final subdivision marker (`g)` versus `(g)`). Its effective date is Sept. 28, 2022, as stated by AO/220/22 and the court's adoption history; the Oct. 26, 2022 Register notice is later publication. The preserved § 205.43 text matches the full-part capture after whitespace normalization; its effective date is Jan. 5, 2026. The amendment inventory records action dates separately from effective dates. Only six operative sections have verified effective dates; an action date alone is not treated as an effective date.

## Limits

The captures are extracted text from official rendered pages, not raw HTML or PDFs. Direct HTTP retrieval met the official site's Cloudflare JavaScript/cookie challenge; no challenge bypass was attempted. The page captures do not package linked forms, embedded media, or external-link targets. Bulk reuse and robots terms have not been confirmed. The rules pages contain source spelling and extraction issues described above; § 200.25 is not active in the dataset. Relevant matrimonial provisions in Part 202 and the Guide to New York Evidence remain uncollected.
