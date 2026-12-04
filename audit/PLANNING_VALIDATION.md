# Initial validation: Chapters 1–13

Date: 2026-12-03. This is a partial construction checkpoint and author/assistant self-review, not independent validation or completion of the requested textbook. It adds Chapter 13, its deterministic task-graph/memory lab, twenty exercises, and solution sketches.

## Current artifacts

The student PDF has **340 actual pages**. Thirteen chapters occupy **319 pages**: 22, 27, 23, 27, 27, 24, 24, 21, 25, 24, 25, 25, and 25. Other pages are ten front-matter pages, three substantive part openers, four bibliography pages, and four index pages. The solutions supplement has **41 pages** and covers **260 exercises**. Typography remains 11-point on 7.5 × 9.25 inch pages. All three requested parts are active; Chapters 14–15 and supporting matter remain.

Chapter 13 develops dependency graphs, bounded planning/search, selective repair, compensation versus invalidation, memory scope/provenance, reflection versus parameter learning, role/message contracts, correlated errors, majority arithmetic, scheduling, and budgeted evaluation. An original diagram shows the main dependency paths; its caption and prose identify additional edges retained in the authoritative code graph. Two tables compare actual repair outcomes and memory categories.

The reference library remains **30 verified downloads**. Selected passages from Reflexion, ReAct, the agent survey, and SWE-bench were consulted, with chapter notes appended to R20, R22, R25, and R23. No current leaderboard performance, replicated paper result, or new third-party download is claimed.

## Checks and actual runs

`make check` passed with 30 verified source hashes, 141 active TeX files, thirteen chapters, 260 exercises, no structural issues, and **51 passing tests**. All **thirteen chapter labs** ran successfully. Final structural checking was repeated after layout edits. The five new tests exercise graph validation/closure/scheduling, selective repair and refreshed approval, stopped/failed partial effects, memory date/source/claim/owner checks, and probability/correlation boundary arithmetic. Existing 46 tests still pass.

`code/ch13_planning.py` uses a fixed eight-node DAG: policy, requirements, availability, selection, approval, reservation, verification, brief. It executes sequentially with a stable ready-node order. The original local service and frozen synthetic corpus are reused. The code has no LLM, actual multi-agent workers, external reservations, notifications, or real human approvals. `code/PLANNING_LAB.md` documents the contract; `audit/ch13-planning.json` contains actual traces.

| Scenario | Node attempts | Student service calls | Student records | State |
|---|---:|---:|---:|---|
| Normal | 8 | 3 | 1 | completed |
| Definite conflict repaired | 12 | 5 | 1 | completed |
| Conflict, repair disabled | 6 | 2 | 0 | failed |
| Conflict, eight-step budget | 8 | 3 | 0 | stopped |

Conflict scenarios contain one separately counted competing staff fixture reservation. The repair preserves policy and requirements, invalidates availability plus its five descendants, selects Cedar, and obtains a new exact approval. The rejected first student write has no effect, so a new generation key is appropriate in this case. Unknown outcomes are explicitly left to Chapter 12's original-key reconciliation, rather than incorrectly treated as safe replacement opportunities.

A normal six-step case is also tested: it stops after the student reservation exists but before verification/brief. Thus stopped orchestration is not equated with no effects. The report includes final evaluation snapshots; an omniscient snapshot is not supplied to a model planner. There is no durable resume, arbitrary replanning, or parallel execution implementation.

## Memory and numerical evidence

The historical fourteen-day student-policy extract passes a naive ten-day comparison but is rejected by recall in December. The current seven-day extract is accepted and does not permit ten days. Recall checks official source/date/access, source identity/hash, memory-owner scope, and exact equality to a newly derived claim record. A correct hash with a forged day count is rejected. Tests cover the 2026-08-01 boundary, owner mismatch, source mutation, and claim mutation. This is an exact source-specific validator, not general semantic memory or a persistent vector store. The campus source file and its frozen Chapter 11 hash remain unchanged.

The regular search-tree example has 121 nodes and 81 leaves for branching three/depth four. Independent three-agent majority probability is `3p²−2p³`: 0.784 at p=0.7 and 0.352 at p=0.4. Under the specified common-coin mixture with rho=0.5, majority is 0.742, pairwise correlation is 0.5 for nondegenerate indicators, and variance-equivalent sample size is 1.5. Correlation is reported undefined for constant indicators or absent pairs. The prose explicitly states that pairwise correlation alone does not specify majority probability and that effective sample size concerns the variance of an average.

Assigned durations `(2,1,2,1,3,2,1,1)` give work thirteen, finish times `(2,1,4,5,8,10,11,12)`, and critical path twelve. These are hypothetical units under ideal scheduling assumptions, not measured latency. The implementation validates finite nonnegative durations. No model-performance experiment is inferred from any arithmetic fixture.

All twenty exercise/solution pairs were checked for consistency with these results and implementation scope. The chapter distinguishes a valid topological order from a complete task specification, invalidation from external rollback, a historical receipt from current state, memory from authority, context adaptation from weight updates, and repeated answers from independent evidence.

## Build and visual review

Both PDFs compile successfully. Final student and solution LaTeX logs contain no overfull boxes or unresolved-reference/citation warnings; the student BibTeX log is warning-free. Mechanical scans find no text blocks outside physical page bounds across all 340 student pages and 41 solution pages.

Contact sheets 26–29 were inspected, covering the Chapter 12 ending, all Chapter 13 pages, bibliography, and index. Readable detail review covered the dependency diagram, memory table/example, independent/correlated-vote derivations, and all three Chapter 13 solution pages. Earlier chapter review evidence remains in prior checkpoint reports. The first build exposed a slightly narrow Requirements node and an overlong inline solution tuple; widening diagram nodes and displaying the tuple resolved both. No font/margin changes or page padding were used.

Final hashes and counts are frozen in `audit/milestone-ch13.json`. Rolling check/lab/render reports represent current state; older milestone records retain historical counts.

## Remaining work

Write Chapters 14–15 and the integrated offline project. Add appendices, selected student answers, study routes, and complete index/bibliography work. Then perform whole-book technical, pedagogical, code, solution, citation, and layout review, and prepare an editable source package excluding the environment and downloaded third-party material. Completion still requires all fifteen chapters and **400–600 actual student-book pages**. The goal remains active.
