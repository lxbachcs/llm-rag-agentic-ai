# Integrated project fixtures

`requests.json` contains 18 authored development/acceptance cases: ten question cases reused from the campus lab, and eight booking-control cases. The top-level corpus SHA-256 binds judgments to the frozen synthetic corpus. Each case separates trusted `context`, application `payload`, trusted harness `execution`, and evaluator-only `expected` fields. `expected` never enters the application call. All accounts and data are fictional; each case has a fresh in-memory service fixed at 2026-12-03 09:00 UTC+07.

Booking cases cover normal completion, missing approval, a reply lost after commit, a request lost before dispatch, budget exhaustion after a write, a date outside the student horizon, no room with sufficient capacity, and a read-only task scope. Fault call numbers count controller transport attempts, including an attempt that never reaches the gateway. Reusing the operation key across separate fresh services does not represent reuse within one persistent account history.

`model_outputs.json` contains four authored text replays, not sampled model outputs. A supported seven-day quote is paired with its actual chunk ID. The other cases change that quote to fourteen days, fabricate a reservation confirmation, or mark a valid-looking response as truncated. The expected statuses test the adapter's contract, not language capability. Model revision `authored-ch15-v1` identifies the fixture set only.

The corpus digest is intentionally checked before evaluation. If the corpus changes, review both positive and negative judgments before updating the digest. These files are transparent development materials, not hidden test data or evidence of generalization. See `code/NORTHBRIDGE_PROJECT.md` for commands, requirements, results, and limits.
