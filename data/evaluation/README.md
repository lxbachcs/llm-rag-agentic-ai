# Evaluation teaching fixtures

`ch11_outputs.json` contains 24 **authored** request summaries, reference outcomes, two sets of authored responses, and rubric judgments. Systems A and B are labels for fixtures, not real models. The scorer reads provided task-pass judgments; it does not infer semantic correctness from text. The required behavior is to answer the applicable supplied fact for the sixteen answerable cases and abstain/request the stated clarification for eight others. The textual references use the fictional campus corpus. Exact dates/audiences are specified in the case when needed.

These visible examples were created for arithmetic and inspection. They are not held-out estimates of the Chapter 9/10 pipeline, a language model, or human annotators. Task success here is a content/applicability/abstention outcome; citation quality uses a separate four-claim fixture rather than being silently included in the task label.

The file also supplies ten confidence/correctness pairs, twelve reference/judge support decisions, and four claims with citation-link judgments. Confidence values, labels, and all latency values are authored. No model, judge, or timed external service was run. Context support differs from having an attached supporting citation. A citation's support flag is an explicit teaching judgment, not an automatic string-match result.

Run `.venv/bin/python code/ch11_evaluation.py`. It computes counts, Wilson intervals, a paired percentile bootstrap (20,000 replicates, seed 2026, resampling whole paired request rows), selective-answer metrics, Brier score, binned calibration error, a judge confusion matrix, citation metrics, and synthetic latency quantiles. NumPy's linear quantile interpolation is declared. It writes `audit/ch11-evaluation.json` and the original scientific figure `book/figures/ch11-evaluation.pdf`.

The resampling illustrates arithmetic under a hypothetical independent-request sampling model. It cannot convert deliberately authored fixtures into a representative population sample, repair leakage, or establish model superiority. The bootstrap also conditions on the supplied single output and judgment per case; it does not include repeated-generation or judge uncertainty.

The fixture records the campus source-file SHA-256. The runner rejects a changed source snapshot so that reference judgments are reviewed instead of silently reused after a policy edit. This verifies bytes, not semantic correctness of the judgments.
