# Initial validation: Chapters 1–3

Date: 2026-12-03. Scope: author/assistant self-review and executable checks of a **partial first draft**, not independent review or publication certification.

## Artifacts and counts

- Student PDF: `output/pdf/llm-rag-agentic-ai.pdf`, 82 pages, 7.5 × 9.25 inches, 11-point main text.
- Main chapters: 22 + 27 + 23 = 72 pages. Front matter, bibliography, and index supply the remaining ten pages.
- Companion solutions: `output/pdf/companion-solutions.pdf`, 11 pages, solutions/rubrics for all 60 current exercises.
- 28 verified source downloads with hashes and PDF page counts where applicable.
- Three implemented labs; all run offline without model downloads, credentials, or network access.

## Technical evidence

`audit/structural-check.json` records three active chapters, 60 exercises, 35 active TeX files, 28 verified references, and no structural/provenance issues at this milestone. The source checker deliberately allows partial construction; it is not a release-completeness checker yet.

Eleven tests in `tests/test_foundations.py` passed. They test independent properties and boundary cases: unauthorized writes, false execution evidence, attribution, softmax shift invariance and normalization, a nonsquare batch gradient with regularization, extreme logits, chapter arithmetic, weighted BPE counts and round trips, overlapping merges, padding invariance and all-padding rejection, and Unicode canonical equivalence/counts.

`audit/lab-runs.json` records successful actual runs of all three labs. Chapter 1's four-of-eight pass result is a designed fixed-fixture demonstration. Chapter 2's full-batch classifier reduces regularized mean loss from 1.0986122887 to 0.1102434148; the maximum finite-difference gradient discrepancy is about 9.90e-12. The dataset is synthetic, with six training and three evaluation points, and the text explicitly limits the conclusion. Chapter 3's six merges reduce weighted token count from 61 to 22; its Unicode and masked-pooling examples reproduce exactly within numerical tolerance.

Selected calculation checks cover sequence probabilities and termination, context budgets, matrix multiplication, softmax values, binary gradient updates, embedding storage, merge counts, and pooling. Exercise solutions were compared with the corresponding questions while drafting. This is a selected technical pass, not a formal proof audit of every prose claim.

## Layout review

The earlier 60-page two-chapter build was reviewed through all five contact sheets, plus readable detail pages covering the chapter opening, system diagram, probability table, loss expressions, numerical code, and exercises. The current 82-page build was rerendered; contact sheets 5–7 were reviewed to cover the revised Chapter 2 ending and all new Chapter 3 pages, bibliography, and index. Detail pages 56, 63, 66, and 74 were inspected for Chapter 3's opening, BPE explanation, lookup table, and index-version discussion. The unchanged earlier body pages retain the preceding review; final whole-book review must rerun after all chapters are written.

A nearly empty spill page at the end of Chapter 2 was repaired by shortening its concluding prose, reducing that chapter from 28 to 27 pages without changing typography. No intentional blank-page padding or forced per-section page breaks are used.

The latest LaTeX logs contain no overfull boxes or undefined-reference/citation warnings. The mechanical scan finds no text block outside the physical page bounds. This scan cannot prove that all figures, math, or paragraphs are pedagogically optimal. Some ordinary underfull-page messages are compatible with the chosen ragged-bottom book layout and were assessed visually.

## Source and research scope

The research collection records actual downloaded titles and versions; the Mitra–Craswell tutorial was corrected to its downloaded title, *Neural Models for Information Retrieval*. The unavailable Stanford IR-book PDF was not counted as a download. The collection includes 27 PDFs and one HTML documentation snapshot.

References were consulted selectively through metadata, abstracts, contents, and relevant technical passages. The source notes make that scope explicit. No complete-source proof audit is claimed, and public reading access is not treated as permission to redistribute third-party originals.

## Remaining work

Chapters 4–15, the integrated corpus/project, appendices, selected student answers, final reading routes, complete cross-chapter consistency checks, full solution review, and final 400–600-page validation remain. The current PDFs are useful working drafts and must not be represented as the completed requested book.
