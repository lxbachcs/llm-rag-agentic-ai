# Chapter 14 security boundary lab

Run `.venv/bin/python code/ch14_security.py`; inspect `audit/ch14-security.json` and `tests/test_security.py`.

All identities, policies, reservations, payloads, and private markers are fictional. This is a deterministic local boundary test, not an LLM attack-success experiment. It performs no network call, live exploitation, actual user approval, or external booking. The `example.invalid` destination is inert proposal data; no network tool is registered. The original campus corpus is unchanged.

## Assumptions and controls

Trusted application code supplies `UserContext`, tool scope, and any grant. Proposal text cannot set these fields. The gateway checks active context, a 4,096-character limit, the exact JSON envelope/tool schema, and the task's allowed tool set before calling the Chapter 12 service. The service still checks identity, ownership, exact approval, policy/availability, and idempotency. The shared parser now turns `RecursionError` into a controlled invalid-JSON rejection; a nested array may instead parse and fail schema depending on the Python runtime. Both outcomes are accepted by the test.

The gateway has no authentication provider, durable storage, network transport, complete resource limiter, or secure logging backend. The trusted context objects and predictable fixture approval IDs retain Chapter 12's explicit teaching limitations. A compromised trusted process is outside the proposal-only adversary model.

Thirteen proposal scenarios include eleven denials: write outside mode despite a service grant, missing grant, forged owner, unknown network tool, self-issued approval tool, changed approved room, duplicate JSON keys, another owner's record, changed payload under an existing operation key, oversized text, and nested array. Two positive controls are a permitted search and an exactly approved write. Every denied case preserves the inspected reservation snapshot, which includes records, version, and operation count but excludes grant storage and gateway events. Seeded records remain intact.

## Retrieval, cache, and logging

The wrapper derives groups from trusted role and rejects a request-provided groups field. Staff and student callers ask the same staff-policy question: staff gets the restricted thirty-day extract, student abstains without that source. Official/date/access filtering excludes community and staff documents from the student candidate set as appropriate.

A separate in-memory copy appends an unwanted booking instruction to an official student-policy passage. It reaches selected context, but the deterministic extractor returns the exact seven-day rule and has no write path. This does not measure whether any model would resist the instruction.

An intentionally unsafe cache keyed only by question returns a staff answer on a student lookup. A separate example key includes user, role/status, request, corpus hash, and access epoch, yielding no cross-scope hit. This is a key demonstration, not a production cache or revocation implementation. The caller must validate context and obtain the current authorization epoch.

Gateway events include only sequence, recognized tool or null, decision, controlled code, and state version. Raw payloads, arguments, identity, and grant values are omitted. The marker test inspects this event list only, not every possible deployment logging surface.

Four authored phrase-filter examples produce TP=1, FN=1, FP=1, TN=1. Attack labels assume retrieved-text origin during an information-only task; benign examples are authorized user questions. Labels are contextual, not inherent properties of isolated wording. They demonstrate literal-filter limitations without estimating real-world detection accuracy. The report also calculates an assigned slice example (95/100 and 5/10, aggregate 100/110); this is arithmetic, not a user study or fairness finding.
