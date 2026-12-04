# Progress

Updated 2026-12-03: complete first draft with chapter-by-chapter technical audit and fixes.

The book contains **416 student pages**, **15 chapters in three parts**, three appendices, 300 exercises, 45 selected answers, fifteen offline labs, and a separate **47-page complete solutions supplement**. The local library has **30 verified downloads**: three books, 26 papers/tutorials/surveys, and one engineering article. Seven additional online sources bring the bibliography to 37 entries. PLAN.md preceded manuscript construction; its 534-page allocation was a plan, not a measured count.

The technical audit reviewed every chapter's prose, mathematical arguments, examples, tables, plots, twenty exercises/solutions, code and fixtures. It corrected numerical cancellation/overflow, mask and index validation, proposal/time error handling, normalized approval digests, ambiguous probability/proof conditions, and citation coverage. All fifteen chapter reports and the completion ledger are in `audit/deep-review/`. The mathematical appendix now uses centered log probabilities and explicit Bayes-rule conditions. Selected answers were cross-checked against the full supplement.

All **72 regression tests**, **15 labs**, **18 integrated development contracts**, **4 authored model replays**, and **8 reused regression contracts** pass. The original evaluation freeze and report remain historical evidence. Revised code is checked against a separate regression manifest; no fresh held-out result is claimed. The teaching corpus, fixture cases and original freeze are unchanged.

Both PDFs compile without warnings or out-of-page text. All 35 student contact sheets and four solution contact sheets were inspected, with detailed views of mathematical, table and figure pages. Concise chapter-end edits removed newly introduced short spill pages. The first-draft baseline PDFs/archive and manifest remain under `audit/deep-review/baseline/` locally.

Current review: `audit/FINAL_REVIEW.md`; proof, supplement, artifact, writing and citation reports under `audit/deep-review/`. Current release gate: `audit/release-gate.json`. Final archive/rebuild evidence: `output/release/verification.json` and `release-manifest.json`. Historical milestone files retain their original counts and are not current release metadata.

Commands: `make check`, `make labs`, `make project`, `make evaluation`, `make pdf`, `make solutions`, `make package`. `make references` is a separate network operation, unnecessary for the offline labs. See RELEASE.md for clean archive verification and environment assumptions.

All data and actions are fictional/local. No trained-model performance, live booking, human study, independent peer review, or production certification is claimed. No author identity, publishing license, remote repository, or public release was assigned. Third-party downloads remain local research copies and are excluded from the delivery archive. Independent review and classroom trials remain later publication activities.
