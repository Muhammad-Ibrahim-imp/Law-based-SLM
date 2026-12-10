# NY Penal Law CJI charge metadata: partial sample

Observed 2026-12-09 through the approved web open/click tool. The artifact contains metadata from the official Penal Law article tables for Articles 100 and 215 only. It does not retain jury-instruction text.

| Article | Table rows recorded | Verified PDF destinations | PDF destinations unknown | “No charge prepared” rows |
| --- | ---: | ---: | ---: | ---: |
| 100 | 6 | 2 | 4 | 0 |
| 215 | 49 | 3 | 43 | 3 |
| **Total** | **55** | **5** | **47** | **3** |

“PDF destinations unknown” counts rows where the table showed a PDF link but its exact destination was not verified. Rows marked “No charge prepared” have no document URL. Charge current/historical status remains “not specified by table” unless the table itself states otherwise; no status is inferred.

Sources: [Article 100 landing page](https://www.nycourts.gov/criminal-jury-instructions-model-colloquies/cji2dny-penal-law-article-100), [Article 215 landing page](https://www.nycourts.gov/criminal-jury-instructions-model-colloquies/cji2dny-penal-law-article-215). Five PDF destinations were verified via the page's own links and are recorded in the JSON metadata.

## Access and completeness limits

The official `robots.txt` URL was not accessible through the approved web tool. No CJI-specific authorization for systematic automated collection was verified. Per the task instruction, collection stopped here: there was no broader article crawl, local scraper, or additional PDF access. The previously observed CJI source check also records direct local HTTPS HTTP 403 and no express reuse license located; reuse remains unresolved. The existing 50-article catalog is not expanded by this sample.

This is a partial, manually observed metadata sample, not a complete charge inventory. Unvisited articles and unverified destinations remain unknown. No completeness claim is made.

## Focused validation

Run:

```powershell
python scripts/validate_cji_charge_metadata_partial.py
```

Expected result: `PASS`, 55 unique rows, Articles 100 (6 rows) and 215 (49 rows), five verified PDF destinations, 47 unresolved PDF destinations, and three “No charge prepared” rows. The validator is local-only and checks metadata shape/counts; it makes no network request.
