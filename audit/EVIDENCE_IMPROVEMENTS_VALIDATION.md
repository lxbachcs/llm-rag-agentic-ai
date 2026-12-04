# Initial validation: Chapters 1–10

Date: 2026-12-03. This is a partial construction checkpoint and author/assistant self-review, not completion of the requested book or independent human validation. The preceding goal turn drafted Chapter 9 and validated its pipeline. This turn adds Chapter 10, its lab, twenty exercises, solutions, and checks.

## Artifacts and sources

The student book has **263 actual pages** at the established 7.5 × 9.25 inch size with 11-point main text. Ten main chapters occupy **244 pages**: 22, 27, 23, 27, 27, 24, 24, 21, 25, and 24. The remainder is front matter, the first two part openers, bibliography, and index. The separate solutions supplement has **32 pages** covering all **200 exercises**.

Chapter 10 covers diagnosis, query rewriting/expansion and drift, independent/dependent subquestions, evidence joins, reranking/diversity, compression, ordering, bounded adaptive search, Self-RAG, tables/graphs, long-context alternatives, and controlled ablations. Its office-contact diagram is an original conceptual example, not an implemented campus record. The directory table preserves Birch's projector attribute as unknown rather than inferring a negative from missing information.

The collection remains **30 verified local downloads**. Selected Self-RAG and Lost in the Middle passages were revisited and their reading notes extended. The original MMR paper was consulted online through the CMU author-hosted copy and publisher metadata; its citation is in `additional.bib` and provenance in `references/WEB_SOURCES.md`. It was not added as another local download. The book's numerical and corpus examples are original, not reproductions of the MMR paper's experiments.

## Checks and actual execution

`make check` passed with 30 source hashes verified, 110 active TeX files, ten chapters, 200 exercises, no structural issues, and **34 passing tests**. The structural checker was rerun after final prose edits. All **ten chapter labs** pass, with actual outputs in `audit/lab-runs.json`. These partial-construction checks are not a final release gate.

`code/ch10_evidence.py` evaluates eight authored **development fixtures** in `data/campus/improvement_queries.json`. Seven have declared required source sections; one invented-word case checks empty retrieval and is excluded from coverage averages. Gold section labels are used only after retrieval. All four comparison variants retain the same corpus, authorization/date filtering, chunks, analyzer, BM25 convention, candidate depth eight, 150-word evidence budget including labels, and maximum two selected blocks.

Actual outcomes in `audit/ch10-evidence.json` are:

| Variant | Complete required evidence | Macro required-section recall |
|---|---:|---:|
| Baseline | 5/7 | 0.785714 |
| Explicit expansion | 6/7 | 0.928571 |
| Expansion plus MMR | 7/7 | 1.000000 |
| Expansion plus parent cap | 5/7 | 0.857143 |

Expansion uses a visible authored dictionary. MMR combines maximum-normalized BM25 with body-token Jaccard similarity at weight 0.5; feasible candidates must fit the remaining budget and ties use chunk IDs. The parent-cap variant permits one chunk per document. These are evidence-selection results, not answer accuracy or held-out generalization.

The traces explain the changes: expansion retrieves the renewal section for a borrowed-book paraphrase; MMR replaces redundant room-related evidence with a missing advance-booking section; the parent cap drops one of two required sections in the same policy. Expansion also introduces a distracting library passage for a projector question without lowering required-section recall. The chapter uses that limitation to explain why coverage alone is insufficient.

A separate authored plan runs three searches, suppresses a capitalization/whitespace duplicate before it consumes a call, and prevents a fourth unique query when the budget is exhausted. Its union contains three source-linked blocks totaling **169 whitespace words**: Alder's attributes, student duration/identity conditions, and the 24 December library notice. This plan has a different budget from the comparison table and is reported separately. It is not autonomous planning or learned multi-hop retrieval, and no model is called.

New tests use an independent MMR fixture to check the relevance/redundancy tradeoff, whole-block budgeting, and duplicate-candidate rejection. They check the parent-cap coverage regression, restricted-source exclusion, explicit unknown/no-positive metric handling, duplicate query suppression, zero-call budgets, and exact-identifier preservation during expansion. Existing tests continue to cover all earlier labs and interfaces.

## Technical self-review

Worked calculations and solution pairs were checked for macro versus pooled coverage, MMR scores and the switching weight 17/21, Jaccard overlap, candidate-coverage bounds, compression ratios with/without labels, effective-date exceptions, serial/parallel search cost, expected adaptive cost, and amortized index cost. The smallest integer reuse count in the cost exercise is fifteen under its stated model.

The text distinguishes candidate coverage, selected coverage, complete evidence, and answer support. It explains that a section-level hit is a suitable fixture unit only for these short sections; arbitrary long sections need finer labels. It separates exact duplicate suppression from semantic redundancy, fixed plans from adaptive decisions, and a learned Self-RAG policy from a generic reflection prompt. Hard call budgets do not imply external-service wall-time deadlines. Hypothetical latency/cost arithmetic is not presented as measured service performance.

Structured examples preserve units, entity keys, unknown values, applicability, and provenance. The conceptual table/graph designs are not described as a deployed database. The full-context comparison is a proposed experiment, not an actual model run. These limitations are part of the teaching scope rather than omitted implementation claims.

## Layout review

Both PDFs compile successfully. Final logs have no overfull boxes, unresolved references/citations, or warnings. Mechanical scans find no text blocks outside physical page bounds in either PDF.

Student contact sheets 20–22 were inspected across the new chapter and ending matter. Readable details were checked for the dependent-search figure, MMR equation/example, structured directory table, and final exercises/summary. All three Chapter 10 solution pages were viewed. The figure initially had an arrow label overlapping boxes; the redundant label was removed and the corrected page rechecked. Repeated ablation prose and reading notes were tightened to remove a three-line spill page. Main type size was unchanged and no blank-page padding was introduced. The bibliography/index remain evolving back matter and need final whole-book layout review.

Hashes and page counts are in `audit/milestone-ch10.json`. Earlier audit reports retain their historical counts. This is an initial author/assistant review, not independent technical or classroom validation.

## Remaining objective

Draft Chapters 11–15, activate Part III before Chapter 12, complete appendices, reading routes, selected student answers, index, and the integrated offline project, then conduct whole-book technical, pedagogical, code, exercise/solution, citation, and layout checks. Package clean editable sources without the environment or third-party downloaded originals/text. Completion still requires **400–600 actual student-book pages** and all fifteen chapters in exactly the requested three parts. The goal remains active.
