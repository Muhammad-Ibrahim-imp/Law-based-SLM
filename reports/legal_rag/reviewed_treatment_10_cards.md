# Subsequent treatment ledger: ten opinion cards

This is an evidence-only supplement for the ten opinion cards in `data/legal_corpus/pending_official/cssa_2026/parent_plus_chart_candidate.jsonl`. It preserves each card and its historical text. The machine-readable record is [reviewed_treatment_10_cards.json](../../data/legal_corpus/pending_official/reviewed_treatment_10_cards.json); reproduce it with `python scripts/build_reviewed_treatment_ledger.py`.

The ledger records later court-authored passages, exact case citations, decision dates, official source URLs, pinpoints, concise source quotations, and SHA-256 hashes of those exact quote strings. The quote hash is not a whole-document hash. The checks stop at source review and do not certify current validity. An unmatched result means no qualifying passage was verified in the bounded source check; silence is not treated as approval or a good-law finding.

| Historical card | Verified result | Subsequent source | Scope |
|---|---|---|---|
| *Troxel v. Granville*, 530 U.S. 57 | Applied, with statutory-fact distinction | *Matter of E.S. v P.D.*, 8 NY3d 150, 158–60 (2007) | Court of Appeals applied Troxel's special-weight requirement and upheld New York's narrower grandparent-visitation statute on this record. |
| *Terry v. Ohio*, 392 U.S. 1 | Applied | *Arizona v. Johnson*, 555 U.S. 323, 326–27 (2009), official U.S. Reports | Applies Terry stop/frisk prerequisites to a traffic stop. |
| *Matter of Tropea v Tropea*, 87 NY2d 727 | Applied | *R.F. v A.H.*, 2025 NY Slip Op 50564(U), *4–5 | Trial court applies individualized relocation factors and child-best-interests emphasis. |
| *People v De Bour*, 40 NY2d 210 | Applied | *People v Caisaguano*, 2023 NY Slip Op 50233(U), *4–5 | Trial court classifies encounter by De Bour levels and finds later forcible stop unjustified. |
| *People v Anonymous*, 158 AD3d 577 | Unmatched in checked official sources | Official reporter decision/motions pages and exact citation searches | Leave denial was excluded as non-merits activity. |
| *F.L. v J.M.*, 173 AD3d 428 | Merits reissued under initials; remains the merits citation | *F.L. v J.M.*, 2019 NY Slip Op 04453, 173 AD3d 428; *F.L. v J.M.*, 2022 NY Slip Op 05590, 209 AD3d 430 | The June 6, 2019 official opinion says it recalled only the March 5 full-name edition, 170 AD3d 409. The 2022 opinion confirms the same decision was reissued under initials. Do not suppress the anonymized card. |
| *Matter of L.S. (Diana A.)*, 195 AD3d 1 | Applied by analogy, with statutory scope limitation | *Matter of Tony S.H. (Katrina F.)*, 199 AD3d 1347, 1350 | Cited for restoration to pre-surrender positions after revocation; Tony concerns extra-judicial surrender under a different subdivision. |
| *People v Romualdo*, 37 NY3d 1092 | Unmatched in checked official sources | Official reporter decision and exact-citation search | No conclusion from silence. |
| *People v Worley*, 40 NY3d 129 | Applied | *People v Cutting* (2023); *People v Furgeson* (2024) | Later departments apply notice and opportunity-to-respond rules to SORA upward departures. |
| *People v Simmons*, 196 AD3d 154 | Later opinion reserves/distinguishes adjacent issue | *People v Campanioni*, 199 AD3d 474, 475 | Campanioni rejects equivalency on the federal knowledge element but expressly leaves Simmons's accusatory-instrument issue open; not an overruling. |

The ledger contains ten distinct card IDs and eight treatment-bearing entries (including the analogy and reserved-question records); two records remain explicitly unmatched. It is not included in, and does not alter, the frozen candidate corpus. The separately identified March 5, 2019 full-name citation (170 AD3d 409) is not present in the frozen candidate; no retrieval filter or eligibility cutoff was added. The anonymized June 6 citation at 173 AD3d 428 remains eligible.
