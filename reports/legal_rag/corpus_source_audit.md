# NY and Federal Corpus Source Audit

Audit completed 2026-12-05. The shared validated corpus has 4,231 rows: 2,530 New York and 1,701 federal. A self-contained 105-row Part 200/205 package is at `data/legal_corpus/ny-rules/chunks.jsonl`.

## Scope and counts

| Source | Corpus rows | Distinct section IDs | Domain |
| --- | ---: | ---: | --- |
| NY Family Court Act (FCT) | 701 | 700 | family |
| NY Domestic Relations Law (DOM) | 175 | 175 | family |
| NY Penal Law (PEN) | 901 | 897 | criminal |
| NY Criminal Procedure Law (CPL) | 592 | 590 | criminal |
| NY CPLR Article 45 | 56 | 56 | both |
| NYCRR Part 200 | 29 | 29 | criminal |
| NYCRR Part 205 | 76 | 76 | family |
| Federal U.S. Code Title 18, release point 119-149 | 1,397 | 1,397 | criminal |
| Federal targeted family-law statutes | 14 | 14 | family |
| Federal rules and forms | 290 | 290 | both/criminal |

The four full NY statute sources contribute 2,369 rows: 876 family and 1,493 criminal. Seven NY section IDs have two printed versions each, adding 14 rows; their applicability is unresolved. NY CPLR Article 45 adds 56 statute rows. The Part 200 package contains 29 rows, and Part 205 contains 76 rows. Federal Title 18 accounts for 1,397 rows; the 14 family-law statute rows are 28 U.S.C. §§ 1738A–1738B (2), 42 U.S.C. § 654 (1), and 22 U.S.C. §§ 9001–9011 (11).

## Checks performed

- All four NY full-law PDF byte counts and SHA-256 hashes match the acquisition manifest; the raw PDF snapshots referenced by statute rows match as well. The PDF extractor reproduces their section IDs, variants, canonical citation routes, and text.
- The standalone 105-row Part 200/205 JSONL package has unique chunk IDs and content hashes. Every row validates, and every referenced raw text snapshot matches its recorded hash and manifest.
- The Part 200 text capture is 41,447 bytes, SHA-256 `47c2366478d3836d8fc93b3e32bf9363879db4ba7fa0cc200c076859ed487fed`. Its inventory records 39 displayed headings, no displayed sections 200.17–200.19, reserved labels, the duplicate § 200.27 rendering, and the § 200.25 quarantine. § 200.26 was repaired against the signed order; the original capture remains unchanged. § 200.23's current-page spellings are retained verbatim.
- The Part 205 capture is 183,533 bytes, SHA-256 `498ecbdbc4a5c4c32bd6c06752d8892e2c7a43894beb432d50579a0f1d2c3efc`. It has 88 headings: 76 operative sections, 10 reserved, and 2 repealed. The DOM inventory found no tables. Forms linked from the page were not captured.
- The three pre-existing NY rule rows were reconciled against the part captures. § 200.9-a's body matches after removing heading/rendering markup. § 205.43 matches after whitespace normalization. § 205.19 differs only at the final subdivision label (`g)` versus `(g)`); its preserved standalone source text remains in the corpus.
- All corpus chunks pass the shared field/content-hash validator; chunk IDs and content hashes are unique. The federal rules totals are 73 criminal procedure, 95 civil procedure, 69 evidence, and 53 appellate rules/forms.

Representative source routes: [FCT § 111](https://www.nysenate.gov/legislation/laws/FCT/111), [PEN § 1.00](https://www.nysenate.gov/legislation/laws/PEN/1.00), [Part 200](https://www.nycourts.gov/rules/part-200-uniform-rules-courts-exercising-criminal-jurisdiction), and [Part 205](https://www.nycourts.gov/rules/part-205-uniform-rules-family-court). Federal Title 18 comes from the [OLRC release point 119-149](https://uscode.house.gov/download/releasepoints/us/pl/119/149/xml_usc18@119-149.zip).

## Limits

The NY Senate anonymous API's machine-readable `activeDate` was unavailable; statute rows therefore retain unknown law status and effective dates, even when printed notes indicate dates. The NY courts capture files are rendered text, not original HTML or PDFs. Direct HTTP retrieval met the official site's Cloudflare challenge, and no challenge bypass was attempted. Bulk reuse and robots terms remain unconfirmed. The capture package excludes linked forms, embedded media, and external-link targets.

Part 200 §§ 200.17–200.19 are absent from the current page inventory, not classified as repealed. § 200.25 is quarantined because the official page and individual section page render an unresolved `1..20` citation. AO/295/25 and the NYS Register say § 200.9-a took effect Jan. 5, 2026; the amendments index says Jan. 6, 2026, so the corpus follows the signed order and Register. Effective dates remain null where official amendment records provide only an action date.

Relevant Part 202 matrimonial rules and the Guide to New York Evidence remain uncollected. Federal statutes are selective: Title 18 has 75 sections marked repealed and 1,322 with unknown status; 34 XML elements were omitted because 32 lacked the expected section identifier and 2 had under 30 characters of text. These counts do not establish complete New York or federal criminal/family coverage.
