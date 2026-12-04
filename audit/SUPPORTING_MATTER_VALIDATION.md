# Supporting-matter checkpoint

All fifteen main chapters and planned supporting reference matter are now drafted. This is a construction/self-review checkpoint; whole-book cross-chapter review and clean source-package verification remain. The goal is not yet marked complete.

## Artifacts and actual counts

The student PDF has **414 actual pages**, within the requested 400–600 range. It contains fourteen front-matter pages, three substantive part openers, 369 main-chapter pages, twenty appendix pages, four bibliography pages, and four index pages. The fifteen main chapters remain 22, 27, 23, 27, 27, 24, 24, 21, 25, 24, 25, 25, 25, 25, and 25 pages. Appendix A has six pages, B five, and C nine. The separate companion solutions PDF has **47 pages**; it is not included in the student-book count.

Added material:

- A three-page reading/teaching guide with full-course, application-focused, and mathematical routes, exercise use, and project-assessment guidance.
- Appendix A: shape checking, vector geometry, probability/conditioning, stable softmax/log-sum-exp, gradients, weighting/expectations, units, and sanity checks.
- Appendix B: environment/build commands, array axes, structured input validation, evidence/state preservation, boundary tests, and experiment records.
- Appendix C: **45 selected answers**, Exercises 2, 8, and 15 from every chapter. These reuse the reviewed companion answers and add explanatory steps for selected calculations. The complete companion still has 300 sketches.

No blank-page padding or enlarged body typography was introduced. Main text remains 11-point on 7.5 × 9.25 inch pages. The index now uses the conventional smaller size (10-point) and fits four useful pages. Selected-answer chapter subsections are unnumbered and omitted from the main contents, removing a short contents spillover. Front-matter running headers now name the notation/reading-guide sections rather than retaining Contents.

## Checks and review

The final structural check reports thirty verified research downloads, 165 active TeX files, fifteen main chapters, three appendices, 300 exercises, and no issues. The checker now counts main chapters separately from alphabetic appendices. An additional alignment check confirms exactly Exercise 1–20 and matching solution IDs in each of the fifteen chapters, plus 45 unique selected-answer references. Counts/hashes are frozen in `audit/milestone-supporting.json`.

The most recent full numerical/interface regression run passed **62 tests**, and all **fifteen chapter labs** passed during Chapter 15 integration. No executable laboratory code changed while adding supporting matter. Chapter 15's full acceptance/ablation evidence is documented in `audit/PROJECT_VALIDATION.md` and `audit/ch15-project.json`.

Mathematical reference examples were checked against the formulas and existing chapter conventions: the 3×2 matrix-vector example returns (4,1,4); normalized (3,4)/(4,3) vectors have cosine 24/25 and squared distance 2/25; shifted logits (-1,0) give approximately (0.2689,0.7311); the stated softmax gradient is (0.2,-0.3,0.1) under one-based target indexing; macro versus pooled evidence coverage is 2/3 versus 1/2. Shape, nonzero-norm, finite-logit, conditioning, and sampling assumptions are stated. The Python excerpt uses a retained final axis for stable row-wise softmax and explicitly discusses all-masked rows and nonfinite-score limits.

The student PDF compiles without overfull boxes or unresolved-reference/citation warnings; the solutions and student BibTeX logs are also warning-free. Mechanical bounds scanning covers all 414 student pages and the previously checked 47 solution pages, with no out-of-page text blocks. Initial supporting build was 416 pages; improving contents/index layout reduced it to 414 without removing substantive text.

Visual review covered front-matter contact sheets 1–2 and ending sheets 33–35, including all new appendices, bibliography, and index. After the contents/index/header changes, affected sheets were inspected again. Readable details were inspected for the array-shape and geometry page, stable-softmax/gradient page, Python code page, and final index page. Earlier Chapter 15 diagram/table and all new solution-page detail checks are recorded in `audit/PROJECT_VALIDATION.md`. The existing main-chapter text layouts are unchanged by the front-matter page-offset change.

## Remaining release work

Complete the whole-book cross-chapter consistency and coverage review; implement and test an allowlisted editable source archive that excludes third-party originals/text and local environments; verify builds/checks/labs from a clean extraction; finalize release instructions and hashes. Author self-review is not independent technical review or classroom validation. No author identity, license, remote repository, or public release has been assigned.
