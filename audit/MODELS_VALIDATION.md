# Initial validation: Chapters 1–5

Date: 2026-12-03. This is a construction checkpoint and author/assistant self-review, not independent review, publication certification, or completion of the requested book. The goal remains active.

## Artifacts and scope

The current student PDF has **140 actual pages** at 7.5 × 9.25 inches with 11-point main text. The five chapters occupy 126 pages (22, 27, 23, 27, and 27 respectively). Front matter, the Part I opener, bibliography, and index account for the other fourteen pages. The companion solutions PDF has **17 pages**, with one numbered answer or rubric for each of the **100 exercises**. All five chapter files are active in the main input list.

The curriculum now explicitly has exactly three parts, in this order: LLMs (Chapters 1–6), RAG (7–11), and Agentic AI (12–15). All three substantive part openers exist; only the first is included because the later chapters have not yet been drafted. Intuition, worked examples, and limitations are present throughout the new chapters.

The reference collection contains **30 verified downloads**, comprising 29 PDFs and one HTML article. The initial 28 sources retain their identifiers. The original RoFormer and FlashAttention papers were added as R29 and R30 for Chapter 4; provenance, SHA-256 values, PDF page counts, extracted text, and selected-reading notes are recorded. Sources were consulted selectively. No full-paper audit or permission to redistribute the originals is claimed.

## Executable evidence

`make check` passes: 30 source hashes verified, 58 active TeX files traversed, five main chapters and 100 exercises counted, no missing labels/citation keys or unfinished markers, and **17 tests passed**. This structural checker intentionally allows a partial manuscript and is not a final release gate. A separate numbering inspection confirmed exactly twenty corresponding solution entries per current chapter.

All five offline labs ran successfully. `audit/lab-runs.json` records the actual runs. The previous three labs retain the scope described in `audit/PILOT_VALIDATION.md`. New evidence:

- **Transformer lab:** a deterministic, untrained two-layer NumPy decoder, width eight, two heads, feed-forward width sixteen, twelve-token vocabulary, and 1,472 parameters. The four-position attention calculation matches the chapter's matrices. Changing a suffix gives zero difference in the earlier logits. Cached versus full computation differs by about 6.66e-16. Tests exercise multiple lengths and a second seed, all-masked-row rejection, cache-position mismatch, local normalization, and permutation equivariance of position-free unmasked attention. These checks establish properties of this teaching implementation, not language understanding.
- **Adaptation lab:** a synthetic 8 × 6 rank-two matrix target, target seed five, initialization seed seventeen, 3,000 updates at rate 0.8. Initial loss is 0.6350286275; final rank-one loss is 0.0965025781, matching the singular-value approximation bound, while rank-two loss is about 6.10e-31. Finite-difference gradient error is about 3.12e-10. The first factor-gradient norms reproduce the asymmetric initialization explanation. Tests also use an independently constructed diagonal target and check the stalled both-zero initialization.
- **Preference arithmetic:** the two-response policy (0.75, 0.25) against reference (0.5, 0.5), beta one, gives margin log(3) and loss 0.2876820725. Tests check a different pair, reversed preference, a strongly negative margin, and invalid beta. No language-model preference training is claimed.

The adaptation curve plots actual losses with a numerical lower plotting guard of 1e-32, below all recorded losses; it does not substitute a higher artificial convergence plateau. The model text distinguishes trainable-parameter counts from total model/training memory and distinguishes a matrix fitting demonstration from empirical LLM adaptation.

## Technical self-review

Selected checks cover attention shapes and scaling, causal target shifts, parameter and KV-cache counts, residual/local normalization behavior, rotary relative-angle arithmetic, low-rank factor shapes and gradients, loss normalization, microbatch weighting, compute estimates, Bradley–Terry probabilities, the finite-response reward/KL optimum, DPO margins, and solution arithmetic. The DPO derivation states finite support, positive reference probability, finite rewards, and the difference between free distribution optimization and a parameterized neural model.

The new prose ties each intervention to a concrete campus-assistant failure, and separates prediction, evidence support, and authorized action. Training data, corpus versions, demonstrations, and preference judgments are not represented as interchangeable. Toy data and hypothetical calculations are explicitly identified. The review does not constitute a line-by-line independent proof or citation audit of the full book.

## Layout evidence

Rendered contact sheets cover the new chapter ranges and changed front matter: current sheet 1, sheets 7–12, plus earlier review of unchanged Chapters 1–3. Readable detail inspection covered the part opener, Transformer normalization/position discussion, low-rank parameter counts and gradients, the actual adaptation curve, DPO derivation and loss, the intervention table, and exercise layout. Both solution contact sheets were inspected, along with the repaired Chapter 4 solution detail.

A nearly empty spill page in the Part I opener was removed by tightening its prose. A Transformer diagram node was widened to fit its label. Long inline tuples in an exercise and solution were displayed separately. Missing table-package support was corrected before accepting the build. Both current LaTeX logs contain no overfull-box or unresolved-reference/citation warnings. Both mechanical PDF scans report zero text blocks outside physical page bounds. These mechanical bounds checks do not establish pedagogical quality or detect every possible layout defect.

## Remaining work

Chapter 6 is next, completing Part I with prompting, decoding, and reliable interfaces. Chapters 7–15, the integrated synthetic corpus and reservation project, appendices, selected student answers, final reading routes, and whole-book consistency/code/layout checks remain. Final page validation must demonstrate **400–600 actual student-book pages** through substantive content. The present 140-page draft is not that completed deliverable. A clean final source package must exclude third-party originals/text and the local environment.
