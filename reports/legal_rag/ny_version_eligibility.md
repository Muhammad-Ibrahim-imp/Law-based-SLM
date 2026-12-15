# New York paired section eligibility

The NY Senate full-law PDF contains seven repeated section IDs. The importer now binds eligibility to the exact section ID and `content_hash`, and stores a half-open `effective_from` / `effective_to` interval where the official compiled statute prints an effective-date boundary. Dates are ISO dates. A boundary printed as “effective until D” ends the preceding interval at D; “effective D” starts the next interval on D.

The current NY snapshot is dated 2026-12-04. Where the source gives an end date but not the prior version's enactment date, ingestion records `version_verified_from` as the snapshot date. That prevents this snapshot from being used to claim historical applicability before it was checked. A changed section hash is marked ineligible until its text is researched.

| Section ID | Variant(s) | Eligibility and boundary | Official evidence |
| --- | --- | --- | --- |
| `FCT/249-a` | 1 / 2 | Variant 1 ends 2030-09-01; variant 2 starts 2030-09-01. The source vintage certifies variant 1 from 2026-12-04. | [NY Senate § 249-a](https://www.nysenate.gov/legislation/laws/FCT/249-A) prints both notes: effective until 2030-09-01 and effective 2030-09-01. |
| `PEN/70.35` | 1 / 2 | Variant 1 ends 2027-09-01; variant 2 starts 2027-09-01. Variant 1 is certified from 2026-12-04. | [NY Senate § 70.35](https://www.nysenate.gov/legislation/laws/PEN/70.35) prints both notes. The proposed S1209A amendment is still shown [in committee](https://www.nysenate.gov/legislation/bills/2025/S1209), so it is not treated as enacted or used to move this boundary. |
| `PEN/155.42` | 1 / 2 | Ineligible: the official note says “Separately amended; cannot be put together.” Neither extracted variant alone is certified as the complete operative section. | [NY Senate § 155.42](https://www.nysenate.gov/legislation/laws/PEN/155.42). |
| `PEN/260.31` | 1 / 2 | Ineligible: these are two distinct sections sharing the number, not sequential versions; the extracted identifier does not disambiguate which provision is intended. | [NY Senate § 260.31](https://www.nysenate.gov/legislation/laws/PEN/260.31) prints “There are 2 § 260.31's.” |
| `PEN/265.45` | 1 / 2 | Variant 1 ends 2027-01-19; variant 2 starts 2027-01-19. The new date is 90 days after the Oct. 21, 2026 enactment of chapter 315. Variant 1 is certified from 2026-12-04. | [NY Senate § 265.45](https://www.nysenate.gov/legislation/laws/PEN/265.45) prints both boundaries; [A1962, signed as chapter 315](https://www.nysenate.gov/legislation/bills/2025/A1962) supplies the 90-day effective-date clause. |
| `CPL/380.70` | 1 / 2 | Variant 1 ends 2027-09-01; variant 2 starts 2027-09-01. Variant 1 is certified from 2026-12-04. | [NY Senate § 380.70](https://www.nysenate.gov/legislation/laws/CPL/380.70) prints both notes. |
| `CPL/380.95` | 1 / 2 | Ineligible: the official note identifies two distinct sections numbered 380.95; the PDF extraction cannot assign a unique section identity. | [NY Senate § 380.95](https://www.nysenate.gov/legislation/laws/CPL/380.95). |

The three unresolved IDs remain out of date-sensitive retrieval until a source representation identifies their separate legal texts. Other NY sections are outside this seven-ID mapping and retain their existing metadata.
