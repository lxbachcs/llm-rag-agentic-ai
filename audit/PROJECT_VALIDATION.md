# Initial validation: Chapters 1–15

This checkpoint completes the fifteen-chapter first draft, not the complete book goal. It precedes supporting matter and whole-book review. It is author/assistant self-review, not independent technical or classroom validation.

The student PDF at this checkpoint has 392 actual pages: 369 main-chapter pages, eleven front-matter pages, three part openers, four bibliography pages, and five index pages. Chapter 15 occupies 25 pages (physical 359–383). The separate solutions PDF has 47 pages and 300 solution sketches. All fifteen chapters have twenty exercises each. The last index page is short and will be reviewed again after supporting matter changes the index. The 400–600-page requirement is not yet satisfied at this checkpoint.

## Executed work

The integration is in `code/northbridge_app.py`; `make project` runs `code/ch15_project.py`. Interface and acceptance documentation is in `code/NORTHBRIDGE_PROJECT.md`; authored input provenance is in `data/project/README.md`. The 18 cases separate trusted context, payload, trusted execution settings, and evaluator-only expected outcomes. The source corpus remains unchanged and its frozen hash is checked before evaluation.

The application connects date/access-aware evidence extraction, optional validated model excerpts, trusted typed routing, the tool gateway, approved reservation execution, operation reconciliation, and current-state verification. The optional model path uses four authored `FixtureModel` replays; no real model/API/human evaluation is claimed. The model validator checks completed exact two-field JSON and unique selected-evidence membership, then derives citation metadata. It does not prove answer relevance or completeness. Booking policy evidence is a prerequisite, not a general equivalence proof between source prose and service rules.

Actual outcomes: retrieval-only 10/18 contracts, zero bookings/records; integrated 18/18, three verified bookings and four records; without reconciliation 16/18, one verified booking and three records; zero evidence budget 3/18, no bookings/records. The fourth integrated record belongs to the correctly reported uncertain budget case. Every case has a fresh service. Four authored model replay checks pass. Full traces, predicates, and hashes are in `audit/ch15-project.json` and `output/project/`.

Five integration tests were added: complete contracts with exact citation verification and actual effects; gateway-mediated recovery of before/after-dispatch faults without duplicates; ablation mechanisms; request authority/gold-field separation; and optional model boundary rejection/acceptance. All 62 tests pass. All fifteen chapter labs pass. Structural checks report thirty verified downloads, 161 active TeX files, fifteen chapters, 300 exercises, and no issues. Existing Chapter 14 behavior remains covered after exposing trusted retrieval-budget arguments on its wrapper.

## Review and build

The chapter's twenty exercise/solution pairs were checked against the actual implementation and report. The prose separates contract conformance from completion fraction and state count; controller attempts from gateway observations; author fixtures from held-out measurement; policy evidence from execution authority; and span support from task relevance. The scorer's original Alder assumption is explicitly disclosed and used in an evaluator-design exercise. No invented latency, user, or model results are reported.

Both PDFs compile. Final logs have no overfull boxes or unresolved reference/citation warnings. Mechanical bounds checks cover all 392 student and 47 solution pages without out-of-page text blocks. Contact sheets 30–33 were inspected; after revising the diagram, affected sheets 31–32 were inspected again. Readable detail checks cover the final architecture diagram, both actual-result tables, and all three Chapter 15 solution pages. The original tall diagram was shortened into two capability branches and placed with its explanation, removing an isolated figure page without altering typography. Chapter 15 headings and table labels are readable; no diagram overlap was observed.

Frozen counts and hashes are in `audit/milestone-ch15.json`. The next work is supporting reference matter, selected student answers and study routes, clean source packaging, and whole-book checks. The goal remains active.
