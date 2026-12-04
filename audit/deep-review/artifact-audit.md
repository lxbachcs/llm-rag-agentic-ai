# Code, data and release artifact audit

## Outcome and scope

All 15 labs and 72 tests pass after corrections. The integrated application retains 18/18 development contracts, 4/4 authored model replays and 8/8 reused regression cases. Scope covers `code/`, synthetic `data/`, tests, build/evaluation/package scripts, manifests and regenerated tables/plots. Source-archive rebuilding is recorded separately in `output/release/verification.json`; interpret its environment limitation below.

## Corrected findings

| Priority | Location | Resolution |
|---|---|---|
| P1 | ch02 loss; ch08 normalization/temperature | Stable centered/scaled arithmetic; numerical boundary regressions. |
| P1 | `code/ch04_transformer.py:50,65` | Reject fractional/Boolean/string token IDs instead of silent integer casting. |
| P1 | ch04 attention allowed-mask validation | Reject additive 0/−∞ passed to the binary mask API; prevent reversed permission semantics. |
| P1 | `code/reservation_service.py:27` | Convert timezone normalization overflow into controlled invalid_time. |
| P1 | evaluation freeze and current release claim | Preserve original freeze/cases/report; explicit current regression manifest and `--regression` mode. Original mode rejects changed code. No silent refreeze. |
| P2 | ch03 masked pooling | Require one-dimensional binary mask matching token rows. |
| P2 | ch05 preference beta; ch08 positive index | Finite-positive beta and integer/non-Boolean index validation. |
| P2 | ch06 JSON interface | Convert parser RecursionError to controlled rejection; mocked runtime branch plus bounded retry checked. |
| P2 | `code/ch12_agent_control.py:19,52` | Validate full chosen proposal before approval; catch controlled approval callback failure without mutation. |
| P2 | ch13 selection/digest | Normalize before hashing/grant and validate operation key before repair suffix. Equivalent instants now have matching recorded approval digests. |

The original 62-test suite grew to 72 through focused boundary tests; some existing tests were extended. Normal authored outcomes remain unchanged. Table/figure values are regenerated from code rather than edited to match desired results. The 20-document/41-section synthetic corpus and original case data are unchanged.

## Reproduction and provenance

`make labs`, `make check`, `make project`, `make evaluation`, `make pdf`, `make solutions` pass. The revised evaluation command also fails if a case fails. `audit-regression.json` checks code/corpus/runner/lockfile plus case hash; `scripts/verify_release.py` checks current report/protocol identity and original freeze preservation. Original no-flag evaluation was deliberately run and rejected the changed application, as expected (`original-freeze-rejection.log`).

The allowlisted archive excludes third-party originals/text, .venv, caches and build products. Pristine extraction hashes are verified before rebuilding. Clean rebuild uses the existing recorded Python environment through a Make override, not a newly installed environment. PDF comparisons use all-page text and 72-dpi pixels, allowing irrelevant PDF metadata differences. The final archive hash identifies the artifact actually checked.

## Claim/status matrix

| Claim | Status | Limit |
|---|---|---|
| Numerical/interface/state regressions pass | Verified | Finite specified inputs and tests, not universal correctness proof. |
| Tables/plots and lab outcomes agree | Verified | Synthetic/authored examples; no real LLM quality/cost claims. |
| Original evaluation history preserved | Verified | Current cases are known regression data, not fresh held-out evidence. |
| Offline teaching route | Verified | After dependencies are available; research download is separately networked. |
| Real authentication, durable distributed state, model agents | Not Runnable In Current Artifact | Deliberately excluded; extensions described, not implemented. |

No unresolved P0/P1 implementation defect identified in reviewed scope. Independent security review, broad fuzzing, fresh-platform installation and production deployment were not run or claimed.

## Clean archive result

Pristine extracted file hashes, 72 tests, all 15 labs, integration and regression commands, and both fresh LaTeX builds pass. All 416 student pages and 47 solution pages reproduce identical extracted text and 72-dpi pixels. `output/release/verification.json` records the final checked archive hash; the external release manifest records delivered artifact hashes.
