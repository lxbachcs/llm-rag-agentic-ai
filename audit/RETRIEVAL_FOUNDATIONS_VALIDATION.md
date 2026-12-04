# Initial validation: Chapters 1–7

Date: 2026-12-03. This is a construction checkpoint, not completion of the full book or independent review. The previous goal turn made concrete progress by adding Chapters 4–5; this continuation adds Chapters 6–7, their code, exercises, solutions, and validation evidence.

## Current artifacts

- Student manuscript: **190 actual pages**, 7.5 × 9.25 inches, 11-point main text.
- Seven chapters occupy **174 pages**: 22, 27, 23, 27, 27, 24, and 24 pages respectively. Remaining pages are front matter, two substantive part openers, bibliography, and index.
- Companion solutions: **23 pages**, covering **140 exercises**, twenty per chapter. New chapter solution numbers were checked against all twenty exercise numbers.
- The entire LLM part has a first draft (Chapters 1–6). The RAG opener and Chapter 7 are active. The Agentic AI opener is authored but remains inactive until Chapter 12. The final architecture remains exactly three parts and fifteen chapters.
- The collection remains at **30 verified source downloads**. No extra source was added beyond the requested 20–30 range. Selected local passages from SLP, GPT-3, Lost in the Middle, the neural-IR tutorial, and BEIR informed the new material. The notes and citations do not claim a full-source audit.

## Checks and actual runs

`make check` passes with 30 verified source hashes, 79 active TeX files, seven chapters, 140 exercises, and no missing labels/citation keys or unfinished markers. **23 tests pass.** The checker permits partial construction and does not establish final release completeness.

All seven offline labs ran successfully; their output is recorded in `audit/lab-runs.json`. New evidence includes:

- **Decoding:** for base probabilities (0.5, 0.25, 0.15, 0.1), temperature 0.5 gives approximately (0.724638, 0.181159, 0.065217, 0.028986). Top-k two gives (2/3, 1/3, 0, 0). Top-p 0.8 gives (5/9, 5/18, 1/6, 0). The seed-42 sample has counts (5595, 2767, 1638, 0) over 10,000 independent draws from that fixed distribution. This tests a sampler, not autoregressive language generation.
- **Validation:** two authored search proposals are accepted and six deliberately invalid fixtures are rejected. Cases cover malformed JSON, extra action fields, Boolean/integer confusion, excessive limits, duplicate keys, and mismatch with a separately supplied trusted capacity. Two-of-eight acceptance is not a model accuracy result.
- **Interface:** a provider-independent protocol and fixture model support an at-most-two-attempt caller. Tests check a valid first response, a truncated but parseable response followed by a valid one, and exhaustion after two invalid responses without consuming a third fixture. No reservation or other external action is executed. The protocol is not a real provider integration.
- **Lexical retrieval:** the six artificial token documents contain nineteen tokens, with average length 19/6. Positional postings, distinct-document counts, Boolean intersections/unions, TF-IDF cosine, and the explicitly positive-IDF BM25 variant reproduce the chapter calculations. The query `student room` ranks D1, D5, D2, D4 by BM25, with scores approximately 1.816947, 1.052276, 0.708400, 0.708400. Equal scores use document-ID order.
- **Metrics:** with declared grades D1=3 and D5=1, the main ranking has precision@3=2/3 and recall/AP/nDCG@3=1 under the documented conventions. A deliberately poorer ranking D2,D1,D4,D5 has nDCG@4 approximately 0.635202. Tests cover known values, short lists, duplicate rejection, zero-IDF and out-of-vocabulary queries, an empty document, and no-positive-judgment reporting.

The new tests use independent small examples where practical, not only the chapter's principal corpus. Source code, data fixtures, and reports remain inspectable. No experiment on a real LLM, pretrained encoder, or human participants is claimed.

## Technical and pedagogical self-review

Chapter 6 connects task contracts, demonstrations, context budgeting, decoding distributions, sequence scores, stopping, validation, bounded repair, and paired evaluation. It distinguishes conditional token probability from factual confidence and makes the origins of trusted constraints explicit. The grammar of several author-citation sentences was corrected across current reading notes.

Chapter 7 states analyzer limitations, the distinction between term/document frequency, exact TF-IDF and BM25 conventions, query-frequency handling, zero-vector behavior, tie rules, and retrieval-metric denominators. Its documents and relevance labels are explicitly artificial. The text distinguishes candidate availability, ranking quality, claim support, and downstream answering. A correct metric calculation is not presented as evidence of real-world retrieval quality.

Selected exercise arithmetic and matching solution explanations were checked while drafting, including filter order, greedy sequence counterexamples, retry independence, paired outcomes, BM25 saturation and length factors, AP truncation, and graded gain. This is an initial author/assistant technical pass, not an independent proof audit of every statement.

## Layout review

Contact sheets 12–16 of the expanded build were visually inspected, covering the new chapter ranges, part transition, bibliography, and index. Detail inspection covered temperature probabilities and the plotted distributions, validation discussion, the Chapter 6 ending, the Part II opener, TF-IDF cosine arithmetic, BM25 term contributions, metric formulas, and solution pages. The solution contact sheet containing Chapters 6–7 was inspected, along with readable details.

A long temperature probability vector was changed from inline to displayed mathematics after an overflow was detected. Redundant lab prose and the Chapter 6 summary were tightened to eliminate a sparse spill page; no typography reduction or blank-page padding was used. Both current LaTeX logs have no overfull boxes or unresolved-reference/citation warnings. Mechanical scans of the student and solution PDFs find no text blocks outside physical page bounds. Those scans are limited and do not prove every page's pedagogical quality.

The final PDF page counts and hashes are recorded in `audit/milestone-ch07.json`. Earlier milestone reports are historical and retain their earlier counts; rolling lab and structural JSON reports describe the latest state.

## Next work

Draft Chapter 8 on dense retrieval and vector search with a transparent toy-vector/hybrid lab, then construct the richer versioned campus corpus and evidence pipeline for Chapter 9. Chapters 8–15, appendices, selected student answers, final reading routes, the integrated reservation project, whole-book checks, and the clean source package remain. Final completion still requires **400–600 actual student-book pages**, all fifteen chapters, and validation against the full objective. The goal remains active.
