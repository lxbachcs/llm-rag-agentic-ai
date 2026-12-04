# Northbridge integrated offline project

Run `make project` from the repository root after installing the locked Python environment. No API key or network connection is used. `make check` runs the structural check and regression suite; `make labs` includes this project with the earlier chapter labs.

The project combines the frozen synthetic campus corpus, access/date-aware lexical retrieval, exact evidence extraction, typed task routing, the tool gateway, and the approved reservation controller. It is a small educational application, not a natural-language booking assistant or a production service.

## Interfaces and authority

`NorthbridgeApp.handle(context, payload, ...)` accepts a trusted `UserContext` separately from the request. A question payload contains `task="question"` and a request with `id`, `question`, `intent`, `audience`, `as_of`, and optional `room`. A booking payload contains `task="book"` and `start`, `end`, `group_size`, `accessible_required`, `idempotency_key`. Unknown fields are rejected; identity, scope, approval, fixture faults, and expected results are not payload fields.

Question answering defaults to the deterministic extractor from Chapter 9. An optional `TextModel` implementation can propose a JSON excerpt, but it has no tool interface. The adapter accepts only a completed response with exactly `claim` and `chunk_id`, a unique nonempty verbatim excerpt in selected context, and a valid derived citation. This checks evidence membership, not semantic relevance or the completeness of an answer. All four supplied model outputs are authored replays through `FixtureModel`; no real model is evaluated.

Booking first obtains the current accessible booking-horizon passage. Missing evidence stops the route. The passage is not a grant or a complete eligibility proof: the reservation service checks current dates, interval, capacity, accessibility, conflicts, owner, student limits, operation key, and exact approval. The controller's transport passes every dispatched tool operation through the gateway. Approval callbacks and scope are trusted harness settings. `app.service.approve` simulates approval in authored cases; it is not a user interface or authentication mechanism.

## Acceptance matrix

| Requirement | Cases/checks | Observation |
|---|---|---|
| Supported, dated, access-aware answers | Ten question cases, including historical/boundary and denied/unknown cases | Seven exact answers, three abstentions; no reservation state |
| Typed authority separation | Request-schema regression tests; student with staff-audience question | Payload authority/gold fields rejected; restricted source not exposed |
| Approved normal booking | B01 | Three tool attempts, one matching active record, verified completion |
| Wait without approval | B02 | One read, no write, awaiting approval |
| Reconcile unknown outcomes | B03/B04 | Four/five attempts respectively, one record each, verified completion |
| Honest budget stop after a write | B05 | Two attempts, one record, uncertain report |
| Enforce date/capacity/task mode | B06/B07/B08 | Declared failures, zero records |
| Optional generation boundary | Four model replays plus malformed-output tests | Supported excerpt accepted; unsupported, fabricated, incomplete responses abstain |
| Reproduce inputs | Corpus hash gate and run manifest | Source, code, fixture, lockfile hashes recorded |

The 18 cases are authored development/acceptance fixtures, not a held-out sample. Ten reuse the earlier teaching questions. Expected outcomes stay in the evaluator; only payloads enter the app. Each case starts a fresh service at the fixed simulator date, so records across cases are counts of independent runs, not concurrent reservations in one shared service.

## Outputs and interpretation

- `audit/ch15-project.json`: all configurations, request traces, evidence, gateway events, service snapshots, check outcomes, four model replays, and hashes.
- `output/project/REPORT.md`: concise actual comparison results.
- `output/project/run-manifest.json`: input/code hashes and Python version.

The integrated configuration passes 18/18 contracts, with three verified bookings and four reservation records. The extra record belongs to the correctly reported uncertain budget case. Retrieval-only passes 10/18; removing operation reconciliation passes 16/18; a zero-word evidence budget passes 3/18. These fractions score the declared mixed contracts. They are neither booking-success rates nor model-accuracy estimates. Disabling booking intentionally changes supported scope; its lower all-task score does not imply that adding writes is always desirable.

`without_reconciliation` removes `get_operation` from the trusted capability set. Both interrupted writes remain uncertain; one committed and the other did not. `zero_evidence_budget` causes all bookings to stop at the policy gate and all questions to abstain. Three question abstentions happen to satisfy their contracts.

## Limits and extension work

State is in memory and disappears on process exit. There is no production login, durable operation store, real transport, natural-language request parser, UI, model API integration, concurrency/load evaluation, or user study. The approved callback is an explicit harness assumption. Source policy and executable rules can drift; the narrow fixtures do not prove their general equivalence. See Chapter 12 for simulator choices such as its hard cancellation cutoff.

To extend the project, state the changed requirement first, preserve a baseline, add separately labeled development and evaluation cases, and inspect both reports and actual state. A real model extension needs collected outputs with pinned model/configuration metadata and relevance evaluation beyond exact-span checks. A persistent service needs atomic writes and operation receipts across restarts. A user interface needs accessible request review and truthful uncertain-outcome recovery. Keep real secrets and personal data out of the teaching trace format.
