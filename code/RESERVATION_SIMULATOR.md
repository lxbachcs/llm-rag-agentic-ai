# Chapter 12 reservation simulator

This is an original fictional, in-memory teaching service. It performs no network calls or external reservations. `ch12_agent_control.py` is a deterministic workflow, not an LLM experiment. Run it with `.venv/bin/python code/ch12_agent_control.py`; inspect `audit/ch12-agent-control.json` and `tests/test_agent_control.py`.

The service exposes `search_rooms`, `get_reservation`, `get_operation`, `reserve_room`, and `cancel_reservation`. The allowlisted tool and exact argument schemas are in `reservation_service.py`. Identity, role, active-account state, and approval are out-of-band trusted application inputs. `approve` is a trusted UI/test harness hook and is not a model tool. Its predictable grant IDs and Python user-context objects are not production authentication or capability security.

## Policy and modeling choices

- The service supports the fictional policy regime effective from 2026-08-01. Earlier service-clock dates are rejected. Defaults use 2026-12-03 at 09:00 UTC+7; no real-time clock advances automatically.
- Student horizon: seven local calendar dates inclusive; duration at most two hours; at most two active future reservations. Staff horizon: thirty dates; duration at most three hours. Starts must be strictly future. Quota counts active records whose start is strictly after the service clock.
- Time is normalized to fixed UTC+7. End must follow start within the same local date. The horizon is a calendar-date difference, not a rolling-hours rule. No daylight-saving or cross-midnight scheduling support is claimed.
- Alder: six people, accessible, no fixed projector. Birch: four people, not accessible, projector unspecified (`None`). Cedar: eight people, accessible, fixed projector. The controller accepts no projector constraint.
- Availability uses half-open intervals; adjacent meetings are allowed with no cleanup buffer. Writes recheck constraints under one process-local reentrant lock.
- Active cancellations require at least one hour before start. This is an explicit simulator hard rule; the corpus's advisory cancellation wording is not by itself an enforcement specification. Cancellation retains the record with status `cancelled`.
- Approval binds trusted user and normalized exact tool/arguments (including the operation key), expires after fifteen simulated minutes by default, and is consumed by an accepted fresh write. Rejected writes do not consume it. Revocation is not implemented.
- Operation records are scoped by `(user_id, idempotency_key)`. Matching replay returns the original receipt without another mutation or fresh grant. Changed payload under an existing key is rejected. Replays still require a valid active user and valid argument schema. Original receipts are historical; current status requires a reservation lookup.

There is no persistence, distributed transaction, real account validation, opening-hours or special-event enforcement, automatic check-in release, physical-room state, or natural-language interpretation. The campus corpus and Chapter 11 frozen source hash are unchanged.

## Controller and results

The input is a structured request with start/end, group size, accessibility requirement, and a stable key. It searches, selects the smallest matching room by capacity then ID, requests scoped approval through a callback, writes, reconciles an unknown outcome when needed, and verifies current fields. It allows at most two write attempts and counts every attempted tool call, including faults. Approval callback work is outside the tool-call count. Call budgets do not implement wall-clock deadlines.

Each scenario starts from fresh state:

| Case | Calls | Reservations | Terminal state |
|---|---:|---:|---|
| Normal approved request | 3 | 1 | completed |
| No approval callback | 1 | 0 | awaiting_approval |
| Lost response after commit | 4 | 1 | completed |
| Lost request before dispatch | 5 | 1 | completed |
| Two-call budget | 2 | 1 | uncertain |

The fault transport raises the same unknown-outcome exception before dispatch or after a completed dispatch. These are deterministic fault injections, not network measurements. The controller reports verified completion only after reading an active record matching owner, room, start/end, group size, and accessibility requirement. This is a statement about the observed record, not a guarantee against later changes. Reports include final service snapshots for evaluation; a real controller would not have omniscient snapshot access merely because the test harness does.
