# Initial validation: Chapters 1–12

Date: 2026-12-03. This is a partial construction checkpoint and author/assistant self-review, not independent validation or completion of the requested textbook. This checkpoint adds Chapter 12, activates the Agentic AI part, and supplies its service/controller code, tests, twenty exercises, and solutions.

## Current artifacts

The student PDF has **315 actual pages**. Twelve main chapters occupy **294 pages**: 22, 27, 23, 27, 27, 24, 24, 21, 25, 24, 25, and 25. The remainder is ten front-matter pages, three substantive part openers, four bibliography pages, and four index pages. The solutions supplement has **38 pages**, covering **240 exercises**. Typography remains 11-point on 7.5 × 9.25 inch pages. All three requested parts are now active; Chapters 13–15 are still unwritten.

Chapter 12 distinguishes proposals, authority, operations, observations, receipts, and current state. It covers typed contracts, identity and exact approval scope, explicit transitions, atomic conflict checks, interval semantics, stable operation keys, reconciliation, cancellation, budgets, verification, and trace/state evaluation. Its original TikZ diagram and three tables explain the actual deterministic workflow and results.

The research collection remains **30 verified downloads**. Selected openings/procedure discussion of ReAct and Toolformer and the saved official effective-agents article were consulted; notes R20, R21, and R28 record scope. The article's living-page snapshot contains updates beyond its original 2024 publication, which the chapter states. No current framework/API recommendation or replication claim is made. No additional third-party download was added.

## Actual execution and tests

`make check` passed with 30 verified source hashes, 131 active TeX files, twelve chapters, 240 exercises, no structural issues, and **46 passing tests**. All **twelve chapter labs** ran successfully. Final structural checking was repeated after prose/layout edits; the implementation and fixtures did not change after the passing code tests. These checks allow partial construction and do not prove release completeness.

The new implementation is `code/reservation_service.py` with `code/ch12_agent_control.py`; its scope is documented in `code/RESERVATION_SIMULATOR.md`. The actual generated report is `audit/ch12-agent-control.json`. Each scenario starts with a fresh in-memory fictional service, fixed clock, synthetic identity, and deterministic controller. There is no LLM, real user approval, network call, or external reservation.

| Scenario | Tool calls | Reservation records | Terminal state |
|---|---:|---:|---|
| Normal approved booking | 3 | 1 | completed |
| Approval callback absent | 1 | 0 | awaiting_approval |
| Response lost after commit | 4 | 1 | completed |
| Request lost before dispatch | 5 | 1 | completed |
| Budget of two calls | 2 | 1 | uncertain |

Approval callback work is not counted as a tool call. Every attempted transport call is counted, including injected failures. The controller allows at most two write attempts and uses one stable operation key. Both fault locations expose the same unknown-outcome observation; reconciliation distinguishes their recorded effects. The two-call case retains a receipt and one active reservation but cannot verify current completion. Reports include a final evaluation snapshot; the controller does not use omniscient snapshot data to choose its actions.

Eight new tests cover meaningful boundaries: exact schemas and trusted identity fields; approval scope/expiry/inactive users; overlap, adjacency, quota, capacity, duration and horizon; matching replay, changed-key payload conflicts, owner visibility and historical receipts after cancellation; competing thread writes; normal/fault/no-approval/zero-to-two-budget controller cases; accessibility and exact cancellation-cutoff boundaries; and controller rejection after a cancellation between write and verification. The existing 38 tests continue to pass. Tests assert state and reporting behavior, not merely output wording.

## Technical scope and self-review

All twenty exercise/solution pairs were reviewed against the implementation and stated assumptions. The half-open interval predicate is `start1 < end2 and start2 < end1`; adjacent intervals do not conflict. The example from 3 December 09:00 to 10 December 20:00 is seven calendar dates but 179 elapsed hours, illustrating the distinction from a 168-hour rule. Budgets zero, one, and two respectively produce no dispatch, search without writing, and a write without final verification under the approving callback.

Trusted identity and grant issuance sit outside tool arguments. Grants bind the user and normalized exact tool/arguments, expire on the simulated clock, and are consumed by a fresh accepted write. Matching recorded replays return the original receipt before fresh-grant validation, with no new mutation. Current-status verification catches later cancellation. The approval IDs are explicitly predictable teaching identifiers, not production bearer-token security.

The simulator enforces the current fictional policy regime only. Its calendar-date horizon, same-day intervals, and one-hour hard cancellation cutoff are explicit implementation choices; the cutoff is stronger than the corpus's advisory wording. It has no persistence, distributed transaction, real account validation, automatic check-in release, opening-hours/special-event enforcement, natural-language interpretation, or physical-room knowledge. The process-local lock does not establish crash durability or multi-process exclusion. The call budget does not implement a wall-clock deadline. These limits are stated in the chapter and code contract.

The twenty-document campus corpus was not modified, preserving Chapter 11's frozen source hash. Existing retrieval/evaluation examples therefore retain their source basis. Model-selection and model-interpretation performance are not inferred from the deterministic controller tests.

## Build and layout review

Student and solution PDFs compile successfully. Final LaTeX logs have no overfull boxes or unresolved-reference/citation warnings; the student BibTeX log is warning-free. Mechanical scans find no text blocks outside physical page bounds in all 315 student pages and 38 solution pages.

Contact sheets 1 and 24–27 were inspected for updated contents, the third-part opener, Chapter 12, and ending matter. Readable checks included the chapter opening, tool table, controller diagram/transition table, outcome table, ending exercises/summary, and all three final Chapter 12 solution pages. Earlier chapters retain the preceding checkpoint's review evidence; adding a contents page shifted their physical page numbers without changing their chapter layouts.

The first build had a short final summary page and a short final solution fragment. Repeated lab directions and solution wording were tightened, reducing the student PDF from 316 to 315 pages and solutions from 39 to 38. Final pages were rendered and inspected again. No font reduction, margin change, blank padding, or artificial page inflation was used. The diagram's arrows and labels are distinct and the tables fit their text widths.

`audit/milestone-ch12.json` freezes final artifact hashes and counts. Rolling check/lab/render reports describe the current state; earlier checkpoint reports preserve historical evidence.

## Remaining work

Write Chapters 13–15: planning/memory/coordination, security/privacy/operation, and the integrated project. Add appendices, selected student answers, study routes, and complete index/bibliography work. Perform whole-book technical, pedagogical, code, solution, citation, and layout checks. Prepare an editable source package excluding the environment and downloaded third-party originals/text. Completion requires all fifteen chapters and **400–600 actual student-book pages**. The goal remains active.
