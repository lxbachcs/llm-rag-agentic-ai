# Supporting matter and solutions audit

## Outcome and scope

Verified: three appendices, preface/notation/study routes, three part introductions, all 300 companion solution sketches, 45 selected answers, bibliography/index, and both PDF layouts. Chapter reports document the individual exercise checks. Selected answers cover exercises 2, 8 and 15 in every chapter and agree with the companion; expanded reasoning does not change the numerical result.

## Findings and resolutions

P1 numerical guidance in Appendix A repeated the uncentered log-probability subtraction that can lose precision for large logits. Replaced it with the centered expression and an equal-1e16 counterexample (`book/appendices/math-reference.tex:95`). P2 added explicit positive-probability conditions for Bayes' rule at line 70. Both agree with corrected Chapter 2. No extra theorem claim is introduced.

P3 chapter 12 and 15 additions pushed short text onto extra final pages. Condensed reading notes, summary and two design-exercise prompts while preserving their questions. Rebuilt PDF ends those chapters cleanly; solution answers remain applicable.

## Coverage matrix

| Claim | Status | Evidence |
|---|---|---|
| 20 exercises and 20 answers per chapter | Verified | `scripts/verify_release.py`; all 300 IDs are unique and ordered. |
| 45 student answers correspond to full supplement | Verified | `book/appendices/selected-answers.tex`, reviewed alongside chapter solutions. |
| Mathematical reference matches chapter conventions | Verified after fixes | Row-token convention, natural logs, unit/shape and conditional assumptions. |
| Reproduction guidance matches supplied artifact | Verified locally | Python appendix, Makefile, RELEASE.md; dependencies installed before offline runs. |
| Current student and solution layouts | Verified within visual scope | 416 and 47 pages; all contact sheets inspected and focused detail views checked; zero physical-bound violations. |
| Solutions are complete formal proofs for every design exercise | Not claimed | They are explicitly solution sketches; design answers can vary with stated assumptions. |

Commands: structural checker, pytest, latexmk for both PDFs, `scripts/render_review.py`. The existing recorded environment is used; a fresh dependency install on every platform and classroom usability trials were not run. No unresolved missing appendix, broken reference, or exercise/answer inconsistency identified. Historical supporting-matter reports retain their construction-stage counts.
