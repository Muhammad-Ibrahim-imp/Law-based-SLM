# NY CJI2d source rights and corpus ceiling

Reviewed 2026-12-09. This audit addresses CJI2d jury-instruction bodies across the corpus, not a selected set of benchmark prompts.

## Finding

No jury-instruction body is eligible for ingestion from the evidence currently on file. The official New York Courts site is the source of the current official internet publication, and its index pages link to the instruction bodies. The catalog at `cji_metadata_catalog_2026-12-09.json` contains 107 verified index/link metadata records and no bodies. The partial Article 100/215 review likewise retained metadata only. There is no verified express license, reuse grant, or alternate authorized current publisher. This is an evidence gap, not a legal conclusion that every instruction is copyrightable.

The site’s Library Services copyright notice states that reproduction, distribution, adaptation, public performance, and display of copyrighted material are governed by 17 U.S.C. It describes the library-copy exception as limited to private study, scholarship, or research and warns of liability for uses beyond fair use. That notice is not a grant for systematic corpus ingestion or redistribution. No terms on the CJI pages or representative PDF establish a suitable license. Direct requests to `nycourts.gov/robots.txt` and the copyright page previously returned HTTP 403; they establish neither permission nor prohibition. Metadata availability and public PDF links do not themselves supply reuse authorization.

New York Courts describes its internet edition as the only current official CJI2d/Model Colloquies publication. Its Penal Law and Vehicle & Traffic Law texts are useful official authorities, but they are not the model instruction bodies. Other jurisdictions’ pattern instructions are not equivalent NY CJI sources. Therefore the current structural ceiling for an authorized CJI-body corpus is **zero body records**. Instruction metadata can support source discovery only. Statutes, interpolated summaries, or other model instructions cannot be counted as CJI2d bodies or substituted for CJI-body retrieval targets.

## Version and citation requirements if permission becomes available

The court’s citation guide requires the instruction title and, where relevant, revision date; a page update date is not a universal instruction version. Any later authorized body record must preserve the official charge/colloquy title, exact official URL, official citation form, the document’s own revision date (or explicitly record it as absent), access date, and a stable source hash. Do not assign a catalog/page timestamp as the body’s revision date. The catalog itself is not an answer source.

## Rights inquiry path (not contacted)

The official CJI pages identify the Unified Court System Committee on Criminal Jury Instructions, Model Colloquies, and Evidence Rules, including co-chairs and committee counsel, but the reviewed pages do not provide a reuse license or a rights-specific contact. The court’s [Office of Legal Information contact page](https://www.nycourts.gov/office-legal-information/contact-us) and [general contact page](https://www.nycourts.gov/about-us/contact-us) are public inquiry routes, not identified as the CJI rights holder. No one was contacted for this audit.

## Development and ranking evidence

The fixed retrieval evaluation contains four jury-instruction questions with literal gold citation targets. Those targets permit citation-retrieval scoring; they do not authorize CJI bodies or provide body-level answer text and a reviewed answer rubric. Current corpus eligibility for authorized CJI instruction bodies remains zero. Keep this source-rights ceiling distinct from question count and citation labels. Synthetic state-holdout drafts remain pending and contain no approved answer keys or verified propositions.

## Sources

- [Official CJI2d and Model Colloquies landing page](https://www.nycourts.gov/criminal-jury-instructions-model-colloquies): describes the committee publication and model-guidance status.
- [CJI2d and Model Colloquies methodology/history](https://www.nycourts.gov/criminal-jury-instructions-model-colloquies/structure-methodology-explained): official status, source structure, and change history.
- [NY Courts Library Services copyright notice](https://www.nycourts.gov/office-legal-information/library-services): reproduction/use notice and limits on library copies.
- [NY Courts CJI citation form](https://www.nycourts.gov/criminal-jury-instructions-model-colloquies/criminal-jury-instructions-2d-model-colloquies): charge citation and revision-date formats.
