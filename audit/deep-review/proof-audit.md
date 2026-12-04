# Proof and numerical audit

## Outcome and scope

Verified after fixes within the stated finite teaching models. Reviewed all fifteen chapters, Appendix A, 300 exercise solution sketches, numerical code, and figure-producing calculations. This is author/assistant technical review, not a formal proof-assistant check or independent peer review. Per-chapter evidence is in `ch01.md` through `ch15.md`.

## Findings, highest priority first

| Priority | Evidence | Correction and status |
|---|---|---|
| P1 | `code/ch02_softmax_learning.py:18`; ch02/09-numerics.tex; Appendix A:95 | Large common logits caused cancellation in loss. Compute centered differences before log normalization. Uniform ±1e16 regression preserves log K. Verified. |
| P1 | `code/ch08_dense.py:8,47`; ch08/02-training.tex and 03-geometry.tex | Raw norm squaring overflowed/underflowed; division by temperature before centering overflowed. Scale vectors first and center logits first. Verified with large/small finite inputs and hand identities. |
| P2 | ch05/03-pretraining.tex and exercise 5.3 | Specify consecutive conditional targets and whether termination is counted. Verified. |
| P2 | ch05/07-preferences.tex | State fixed finite support, positive differentiable probabilities and parameter-independent reward for score-function identity. Verified. |
| P2 | ch05/08-dpo.tex | Added global justification J=β log Z−β KL(π∥π*) rather than relying only on a stationary point. Boundary distributions covered under positive reference/finite reward/β>0. Verified. |
| P2 | ch05/10-lab-exercises.tex | Added projection derivation of the Frobenius rank-one residual; distinguish MML spectral background from this calculation. Verified. |
| P2 | Appendix A:70 | State positivity conditions for both conditional probabilities in the displayed Bayes formula. Verified. |

## Claim/status matrix

| Chapters | Status | Checks |
|---|---|---|
| 1–3 | Verified | Chain rule, probability/truth distinction, losses, gradients, KL, matrix/embedding shapes, BPE counts and masked pooling. |
| 4 | Verified | Scaling variance assumptions, convex combinations, causal induction, permutation equivariance, RoPE identity, 1,472 parameters and 160 cached entries. |
| 5–6 | Verified | Low-rank factor gradients/SVD residual, regularized optimum/DPO, token/FLOP units, greedy counterexample, sampling transforms and conditional retry assumptions. |
| 7–8 | Verified | TF–IDF/BM25 variants, AP/nDCG denominators, unit-vector identity, ANN trace, RRF counterexample, contrastive gradients/storage units. |
| 9–10 | Verified | RAG sequence/token mixtures, overlap/offset arithmetic, evidence-budget selection, MMR switch 17/21, joins, cost and compression examples. |
| 11 | Verified | Wilson, paired bootstrap, Brier expectation, ECE bins, confusion counts and latency quantile convention. Assigned observations are not empirical model measurements. |
| 12–13 | Verified | Attempt-budget induction with call/callback termination assumptions; dependency closure, work/critical path; majority polynomial and specified common-coin joint model. Pairwise correlation alone does not determine majority accuracy. |
| 14–15 | Verified | Conditional event chain, slice denominators, all-checks case predicates, ablation totals and completion/effect distinctions. |
| Appendix A/selected solutions | Verified | Shapes, norm/distance example, conditioning, stable normalization, finite differences, covariance and macro/pooled arithmetic agree with chapters. |

Commands run: focused chapter suites, all chapter programs, `make check` (72 passed), `make labs`; regenerated all five computed plots. Arithmetic recomputed from declared inputs; no GPU, trained LLM, external-service benchmark or statistical generalization experiment run. No unresolved P0/P1 proof defect identified within this scope. Future extensions must re-establish assumptions rather than inherit these finite examples as universal guarantees.
