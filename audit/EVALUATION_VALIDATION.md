# Initial validation: Chapters 1–11

Date: 2026-12-03. This is a partial construction checkpoint and author/assistant self-review, not independent validation or completion of the requested book. The preceding goal turn completed Chapter 10's draft; this turn adds Chapter 11, its code/data/figure, twenty exercises, and solutions.

## Current artifacts

The student PDF has **288 actual pages**. Eleven chapters occupy **269 pages**: 22, 27, 23, 27, 27, 24, 24, 21, 25, 24, and 25. The rest is front matter, two part openers, bibliography, and index. The solutions supplement has **35 pages**, covering all **220 exercises**. Main typography remains 11-point on 7.5 × 9.25 inch pages. Parts I (LLMs) and II (RAG) now have first drafts; Part III must be activated before Chapter 12.

Chapter 11 explains contracts, datasets/splits/leakage, component versus task metrics, citations, abstention, calibration, model/human judge errors, sampling assumptions, Wilson intervals, paired bootstrap, robustness, latency/cost, and reproducible reporting. Its plot comes from actual numerical execution on explicitly authored fixtures.

The collection remains **30 verified local research downloads**. Selected RAGAS, BEIR, and SWE-bench passages were consulted and their notes extended. The official NIST handbook's Wilson interval page was consulted online and recorded in `references/WEB_SOURCES.md` and `additional.bib`, without another local download. NIST is cited as undated with a consultation date. The downloaded SLP draft is now represented as an online manuscript (`misc`) rather than a published book entry with a missing publisher; its research-catalogue classification remains a book. The catalogue generator preserves appended chapter consultation notes when regenerated.

## Checks and actual runs

`make check` passed with 30 verified source hashes, 120 active TeX files, eleven chapters, 220 exercises, no structural issues, and **38 passing tests**. Structural checking was rerun after final source/citation changes. All **eleven chapter labs** ran successfully; `audit/lab-runs.json` contains the latest outputs. These checks permit partial construction and do not prove final release completeness.

`data/evaluation/ch11_outputs.json` contains 24 authored A/B response pairs, reference outcomes, task-pass judgments/rationales, and assigned latency values. Sixteen cases are answerable and eight require abstention/clarification. A source-file SHA-256 freezes the campus snapshot; the runner rejects a changed snapshot pending judgment review. The code aggregates supplied labels rather than semantically judging response text. No model, judge, human study, or external-service timing experiment was run.

Actual numerical results in `audit/ch11-evaluation.json` include:

- A: 15/24 task passes, 19 answers, 12 correct answers, 3 appropriate abstentions; B: 18/24 passes, 18 answers, 13 correct answers, 5 appropriate abstentions. Answer coverage and precision are reported separately from task success.
- Paired counts: 13 both-pass, 2 A-only, 5 B-only, 4 neither. The observed mean difference is 0.125. The seeded paired percentile bootstrap uses 20,000 replicates, seed 2026, whole request pairs, and linear quantiles; its interval is approximately [-0.083333, 0.333333]. This is arithmetic under a hypothetical sampling model, not a population inference from authored cases.
- Wilson intervals at z=1.96 are approximately [0.427096, 0.788409] and [0.551002, 0.880008] for A/B. Their scope and approximate frequentist interpretation are explained.
- Ten confidence/correctness examples give Brier score 0.17175 and ECE 0.155 under bins [0,0.5), [0.5,0.8), [0.8,1]. Threshold 0.8 answers four with precision 3/4; threshold 0.85 answers three with precision 2/3. Zero answers yield undefined precision/risk rather than perfect values.
- The authored support judge has TP=6, FN=2, FP=1, TN=3: accuracy 0.75, precision 6/7, recall 0.75. Four claim/citation examples have context-support fraction 3/4, link precision 2/4, and claim-level citation completeness 2/4.
- Assigned synthetic A latencies have mean 182.5 ms, median 181.5, and linear p95 289.7; B has mean about 245.83, median 245, and p95 378.25. These values are explicitly not measured service or script timings.

Four new tests check Wilson boundary/complement properties and invalid counts; paired resampling identity, seeded reproducibility, and shape checks; selective empty denominators and calibration bin boundaries including invalid edges; and distinct judge/citation denominators. Existing tests continue to pass. The original figure is `book/figures/ch11-evaluation.pdf`.

## Technical and pedagogical self-review

All twenty exercise/solution pairs were checked while drafting. Worked examples distinguish percentage points from relative improvement, macro versus pooled denominators, support versus applicability, calibration versus discrimination, judge precision versus base-rate changes, and linear versus nearest-rank quantiles. The Brier expectation is derived as (q−p)²+p(1−p); the zero-error Wilson example gives about 0.27754 for n=10.

The manuscript does not call these fixtures held-out evaluation. It explains how a real held-out comparison would freeze settings, group dependent cases, avoid gold leakage, obtain audited labels, and measure actual resources. Bootstrap replicates are not additional independent requests; fixed-label resampling does not include judge or generation uncertainty. Passing executable tests is scoped to their coverage rather than treated as universal correctness.

## Layout and source checks

Both PDFs compile successfully. Final student and solution LaTeX logs have no overfull boxes or unresolved-reference/citation warnings. The student BibTeX log is also free of warnings after the draft/undated metadata corrections. Mechanical scans find no text blocks outside physical page bounds.

Student contact sheets 22–24 were inspected, covering Chapter 11 and ending matter. Readable checks covered the paired/bootstrap discussion and figure, and all three Chapter 11 solution pages. The plotted histogram and calibration labels are readable in grayscale. Three malformed equation endings were corrected after the initial build failure; a long inline exercise data vector was moved to display math to eliminate overflow. No font reduction or blank-page padding was used. Earlier chapter review evidence remains in prior checkpoint reports.

Final artifact hashes and counts are in `audit/milestone-ch11.json`. Rolling structural/lab/render reports describe the current state; older checkpoint reports retain historical counts.

## Remaining work

Write Chapters 12–15 and activate the Agentic AI part; implement the local tool/agent/reservation project; add appendices, reading routes, selected student answers, and final index/bibliography work; then perform whole-book technical, pedagogical, code, solution, citation, and layout review. Prepare a clean editable-source package excluding the environment and downloaded third-party originals/text. Completion requires **400–600 actual student-book pages** and all fifteen chapters in exactly the requested three parts. The goal remains active.
