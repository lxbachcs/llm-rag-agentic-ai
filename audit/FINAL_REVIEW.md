# Technical audit and corrected first-draft release

The chapter-by-chapter audit is complete. The corrected book has **416 student pages**, **15 chapters**, **300 exercises**, and a **47-page solution supplement**. Thirty downloaded research documents remain verified. The bibliography has 37 used entries, including seven additional online sources.

## Reports

- [Proofs and numerical reasoning](deep-review/proof-audit.md)
- [Appendices and solutions](deep-review/supplement-audit.md)
- [Code, data and reproducibility](deep-review/artifact-audit.md)
- [Writing and consistency](deep-review/writing-audit.md)
- [Citations and sources](deep-review/citation-audit.md)
- [Chapter ledger](deep-review/chapter-ledger.json), with reports `ch01.md`–`ch15.md`

The audit corrected loss cancellation, vector/temperature overflow, token/mask/type validation, timestamp overflow, full proposal validation, normalized approval digests, proof conditions and ambiguous counts. Appendix A and citation coverage were aligned with those fixes. The normal authored results remain unchanged. All 72 tests, 15 labs, 18 development contracts, four model replays and eight reused regression cases pass.

The original code freeze, cases and evaluation report are preserved. Current code is checked against an explicit post-audit regression manifest, and the original evaluation mode correctly refuses changed code. The eight reused cases are not a fresh held-out evaluation. This is a material provenance correction, not a new model-performance claim.

Both PDFs compile without warnings, unresolved references/citations or overfull boxes. Mechanical scans find no text beyond physical page bounds. All 35 student contact sheets and four solution contact sheets were inspected; readable detail views cover the revised passages, core diagrams, mathematical results, plots and tables. Short chapter-end spills were removed by concise editing. Figure values derive from rerun numerical labs.

The original construction review and baseline release files remain in `deep-review/baseline/`; earlier milestone reports are historical. Current mechanical gate is `audit/release-gate.json`. The final archive, hashes and clean-extraction/rebuild evidence are in `output/release/`. Clean rebuilding uses the recorded existing Python environment and compares all page text and 72-dpi pixels; it does not establish fresh installation on every platform.

No unresolved P0/P1 issue was identified in the reviewed teaching scope. This is author/assistant technical review, not independent peer review, production security certification, a real-model experiment or a classroom trial. The local synthetic service has no external effects, real authentication or durable database. Third-party research copies are excluded from the editable delivery archive.
