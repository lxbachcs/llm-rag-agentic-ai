# Initial validation: Chapters 1–9

Date: 2026-12-03. This is a partial construction checkpoint and author/assistant self-review, not completion of the requested book or independent human validation. The previous goal turn made concrete progress on Chapter 8 and the corpus foundation; this turn drafts and validates Chapter 9.

## Current artifacts

The student manuscript has **237 actual pages** at the established 7.5 × 9.25 inch size and 11-point main type. Nine main chapters occupy **220 pages**: 22, 27, 23, 27, 27, 24, 24, 21, and 25. Remaining pages are front matter, two substantive part openers, bibliography, and index. The solutions supplement has **29 pages** and covers all **180 exercises**, twenty per chapter. Chapter 9 has approximately 9,500 source words including TeX notation and exercises, an original pipeline figure, worked calculations, a full synthetic trace, and a chapter lab.

The collection remains at **30 verified research downloads**. Chapter 9 selectively revisits the locally downloaded RAG and FiD methods; their physical methods pages were visually inspected, including the RAG equations. The selected-reading notes were extended. No extra research download was needed. The twenty campus documents are original synthetic teaching data, separate from that research collection.

## Checks and execution evidence

`make check` passed with 30 verified source hashes, 99 active TeX files, nine chapters, 180 exercises, no structural issues, and **31 passing tests**. The structural checker was rerun after final prose edits. All **nine offline chapter labs** pass; `audit/lab-runs.json` records their actual runs. The checker intentionally permits partial construction and is not proof of final release completeness.

The new `code/ch09_rag.py` entry point reuses the source-preserving, date/access-aware pipeline in `code/campus_rag.py`. Its full report is `audit/ch09-rag.json`. Actual outcomes include:

- Twenty synthetic documents with forty-one headed sections; ten typed requests yield the expected seven extracts and three abstentions. These are authored fixtures, not a measured model-accuracy estimate. No language model is called.
- The current student request has fourteen eligible documents, six selected blocks, and 347 whitespace words including evidence labels. The top chunk is the current student advance-reservations section, with BM25 score approximately 20.144535 under the eligible-chunk index. Its supported answer is the seven-day rule at chunk character interval `[0,66)`.
- Historical and boundary-date requests select the fourteen-day and seven-day versions respectively. Staff access yields the thirty-day rule; a staff question with student access abstains. Maple's capacity and a personal printing balance are not fabricated.
- Removing expected-answer fields from the request leaves its complete pipeline output unchanged. Gold labels are used by the runner's assertions, not by retrieval or extraction.
- Setting the evidence budget to zero preserves candidates and scores but selects no blocks and causes abstention. This checks dependence on selected evidence, not model hallucination behavior.
- Fixed retrieved-set weights (0.6,0.4) and conditional target-token probabilities (0.8,0.5)/(0.3,0.9) yield sequence and token mixture probabilities 0.348 and 0.396. The exercise fixture yields 0.216 and 0.2496.

Two new tests reject overlapping family versions and duplicate source IDs, and distinguish the latent-document assumptions with an independent example: weights (0.5,0.5), rows (1,0)/(0,1) give sequence probability zero and token probability 0.25. One-token mixtures agree; invalid probability inputs are rejected. Existing tests continue to check date/access boundaries, untrusted-page exclusion, original character offsets, overlap, whole-block budgets, and altered citation claims/hashes/IDs.

## Technical and teaching review

The chapter explicitly distinguishes a general retrieve-then-prompt pipeline, RAG's sequence/token latent-document formulations, FiD's separate passage encoding and joint decoder access, and the lab's deterministic exact extraction. The teaching mixture normalizes weights over a fixed retrieved set and does not claim to account for missing evidence outside it. Attention calculations isolate encoder score counts rather than asserting a total runtime speedup.

The corpus uses trusted metadata and half-open effective intervals. Effective dates are not publication/availability timestamps. Audience and permissions are separate. The baseline filters before constructing its small lexical index, so IDF statistics can differ by eligible set; the prose does not silently compare these scores as calibrated probabilities.

The chunker preserves original section whitespace and code-point offsets. Canonical-document hashes include metadata; the corpus hash covers raw file bytes; shortened identifier suffixes are not cryptographic guarantees. The evidence budget counts whitespace words, not model tokens. Exact-span verification establishes local provenance under the selected records, not arbitrary semantic faithfulness, truth, or corpus-wide completeness.

The chapter explains caches and coherent snapshot updates as designs; the lab does not claim to implement a production cache or concurrent index service. The optional real-generator interface is documented but not executed. The end-to-end integrated reservation project still belongs to later chapters.

All twenty exercise/solution pairs were checked while drafting, including mixture values, separate/concatenated attention counts, interval boundaries, chunk windows, offset mapping, token budgets, greedy packing, attribution, cache invalidation, and evaluation scope. This remains an initial self-review, not independent certification of the book.

## Layout review

The student and solution PDFs build successfully. Their final logs contain no overfull boxes, unresolved citations/references, or warnings. Mechanical scans find no text blocks outside physical page bounds in the 237-page student book and 29-page solutions supplement.

Student contact sheets 18–20 were inspected across the new chapter and ending matter. Readable detail checks covered the pipeline figure, latent-document equations, whitespace/offset example, the final exercises/summary page, and all three Chapter 9 solution pages. The original RAG and FiD methods pages were also viewed. A long inline date interval was rewritten in prose to fix an overfull box. Repeated lab instructions and the chapter summary were tightened to remove a three-line spill page, without changing type size or adding page padding. Earlier chapters retain their previous review evidence.

Final PDF hashes and counts are recorded in `audit/milestone-ch09.json`. Earlier checkpoint reports retain their historical counts; rolling reports describe the current state.

## Remaining work

Draft Chapters 10–15, activate Part III before Chapter 12, add appendices/reading routes/selected student answers, complete the integrated offline project, and perform whole-book technical, pedagogical, code, solution, citation, and layout checks. Prepare a clean source package excluding downloaded third-party originals/text and the local environment. The complete book must have **400–600 actual student pages** and all fifteen chapters in the requested three parts. The goal remains active.
