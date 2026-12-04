# Chapter 13 planning lab

Run `.venv/bin/python code/ch13_planning.py`. The actual report is `audit/ch13-planning.json`; tests are in `tests/test_planning.py`.

This is a sequential deterministic DAG executor, not an LLM planner or a multi-agent execution. It uses the frozen synthetic campus corpus and the in-memory Chapter 12 service. No external bookings, notifications, model API calls, or human studies occur.

## Graph and repair

Tasks are policy, requirements, availability, selection, approval, reservation, verification, and brief. The code declares their exact dependency map, rejects missing dependencies/cycles, and chooses a stable ready-node order. A successful node produces a structured Python object. The input is the authored structured student request; this lab does not implement a general natural-language input parser or universal event planner.

A conflict fixture inserts one competing staff reservation after the first student approval. The student's write is definitely rejected. The executor invalidates availability and all descendants, preserving policy and requirements under a fixed clock, fixed source snapshot, and unchanged request. It searches again, selects Cedar, obtains a new exact approval, and uses a generation-specific key for that new operation. This key change is appropriate only after the definite no-effect rejection; unknown outcomes need Chapter 12's original-key reconciliation instead. Network fault handling is not duplicated in this extension.

One node attempt consumes one step. Service calls made by the student's executor are counted separately. The staff fixture write is an environment event outside that call count. Approval is a trusted harness node and no actual user click is claimed. A maximum step count and a maximum repair count bound the loop. The executor's stopped status describes incomplete orchestration, not absence of effects. Final snapshots are evaluation data, not information granted to a model planner.

| Scenario | Steps | Student tool calls | Student records | State |
|---|---:|---:|---:|---|
| Normal | 8 | 3 | 1 | completed |
| Conflict repaired | 12 | 5 | 1 | completed |
| Conflict, repair disabled | 6 | 2 | 0 | failed |
| Conflict, budget eight | 8 | 3 | 0 | stopped |

Each conflict scenario also has one staff fixture reservation. A separately tested normal six-step run stops after creating a student record and receiving its receipt, before verification. No brief is produced for a noncompleted run. Output invalidation does not roll back service state. Durable restart, external clock changes, policy changes during a run, generic replanning, and actual parallel scheduling are outside this implementation.

## Memory and arithmetic

`policy_memory` extracts a known student-window sentence from the actual synthetic source. `recall_policy` checks source identity/hash, official authority, effective date, source access, memory-owner scope, and equality with a newly derived claim record. It is an exact extractor/validator, not semantic-memory retrieval or general summarization. Historical fourteen-day memory is rejected on and after 2026-08-01. The current seven-day memory does not permit a ten-day request; naive reuse of fourteen would.

The vote calculation specifies a common-coin mixture: with probability rho, all agents share one Bernoulli(p) correctness outcome; otherwise they draw independently. For p=0.7, n=3, rho=0.5, independent majority is 0.784 and mixture majority is 0.742. Pairwise correlation is rho for nondegenerate indicators and n>1; absent/degenerate correlations are reported as null. The variance-equivalent sample size is 1.5 for the main example, not a majority-accuracy formula. These are exact arithmetic, not measured model performance.

Assigned task durations (2,1,2,1,3,2,1,1) give total work thirteen and ideal critical path twelve. Durations are hypothetical units, not measured script/service/human latencies. The actual executor remains sequential.
