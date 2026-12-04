# Introduction to Large Language Models, RAG, and Agentic AI

## 1. Goal and current state

**Audited first draft:** thirty verified local research documents; fifteen chapters in three parts; 416 student-book pages; 300 exercises, 45 selected answers, three appendices, and fifteen offline labs. The separate solutions supplement has 47 pages. All chapters have received a technical audit; 72 regression tests pass. The eight previously known evaluation cases are now explicitly labeled post-audit regression reuse, with the original freeze preserved. See `PROGRESS.md`, `RELEASE.md`, and `audit/FINAL_REVIEW.md`.

Write an original **English undergraduate textbook**, with **15 chapters** and **400–600 actual compiled pages**. Working subtitle: *From Language Prediction to Reliable Knowledge Systems*. The intended reader has introductory programming experience and high-school algebra. Vectors, probability, logarithms, gradients, evaluation, and state machines are introduced when needed. This is a first course, not a catalogue of frameworks or a graduate research monograph.

This plan was written after beginning a 28-document primary-source collection on 3 December 2026, before constructing the manuscript. `PROGRESS.md` records current completion and actual page counts; allocations here are targets, not claims that pages have been written.

The deliverable is a complete first draft with editable LaTeX, a compiled PDF, an inspectable reference library, original figures, exercises, selected answers, companion solutions, executable CPU-sized labs, and validation records. Independent human technical review and classroom trials are later publication activities; automated checks and author self-review must not be described as independent review.

## 2. Teaching and production principles

Adopt the following pedagogical and production choices:

- Explain a concrete question before introducing notation. Pair definitions with intuition, a worked example, and a boundary case.
- Use a modular LaTeX source tree, numbered examples and exercises, a subject index, reading notes, and reproducible companion code.
- Keep mathematical assumptions visible and distinguish predictions, empirical evidence, and guarantees.
- Write summaries that connect to the next chapter. Provide both sequential and application-focused reading routes.
- Track actual PDF pages, not estimates or downloaded reference pages. Use normal textbook typography without blank-page padding, forced one-topic-per-page layouts, or oversized type.

Use a 7.5 × 9.25 inch page size, 11-point type, and approximately 0.8-inch margins. Figures must be readable in grayscale. All prose, exercises, datasets, and artwork are original. No author identity, publication license, publisher, or endorsement is assigned without instruction.

## 3. Reader promise and scope

By the end of the book, students should be able to explain how a token predictor is trained, calculate a small attention example, build a retrieval pipeline, implement a bounded tool-using controller, and evaluate the complete system with reproducible evidence. They should be able to diagnose an unsupported answer, a retrieval miss, a misleading metric, an unauthorized action, and a failed tool execution as different failures.

The core assumes Python functions, loops, dictionaries, and basic data structures. Mathematical refresher material covers sums, vectors, matrices, conditional probability, logs, derivatives, and expectations. Optional sections develop low-rank adaptation, preference objectives, latent-document RAG, approximate search, and statistical intervals without making these prerequisites for using the system.

Cover model architecture, training and adaptation, prompting and inference, lexical and neural retrieval, corpus engineering, RAG, evaluation, tools and agent control, planning and memory, security and responsible deployment, and an integrated capstone. Multimodal models, mixture-of-experts, graph retrieval, and multi-agent designs receive bounded introductions. Full distributed pretraining, advanced RL proofs, robotics, frontier-model comparisons, and exhaustive vendor SDK tutorials remain outside the core.

The book explains mechanisms and limitations rather than claiming a universal recipe. Retrieved text can be false, obsolete, irrelevant, or malicious. An agent's proposed action is not authorization. A fluent explanation is not evidence of correctness. Evaluation estimates performance for a specified task and sample.

## 4. Reference research and provenance

Collect **30 documents**: three author-hosted books, 26 primary papers/tutorials/surveys, and one official engineering article. The initial 28-document collection was extended with the original RoFormer and FlashAttention papers while drafting Chapter 4, preserving all earlier source identifiers. `references/manifest.json` records source and resolved URLs, retrieval time, exact file, checksum, PDF page count, and download status. `references/CATALOG.md`, `references/COVERAGE.md`, and per-source notes explain their roles. Preserve full text for local research only under `references/text/`.

Book foundations: Jurafsky and Martin's *Speech and Language Processing* draft; Deisenroth, Faisal, and Ong's *Mathematics for Machine Learning*; Prince's *Understanding Deep Learning*. Research threads include Transformer, BERT, GPT-3, compute allocation, instruction tuning, LoRA, DPO, DPR, Sentence-BERT, RAG, Fusion-in-Decoder, long-context use, RAG evaluation, BEIR, HNSW, ReAct, Toolformer, Reflexion, SWE-bench, indirect prompt injection, agent surveys, and Self-RAG. A neural-IR tutorial supplies the lexical-to-neural bridge. Anthropic's 2024 agent article is treated as a dated engineering perspective, not an up-to-date API specification.

Use author/institution/repository downloads. Public reading access does not grant arbitrary redistribution or figure reuse. Keep third-party originals and extracted text out of public source packages. Draft original prose, figures, exercises, and synthetic data. Use short attributed quotations only if they add teaching value; chapter epigraphs are optional, not a requirement inherited from the examples. Read source sections before using a technical claim. Record selected-reading scope honestly; do not describe metadata checks as full-paper audits.

Separate original-paper mechanisms from later broad terminology. In particular, distinguish the latent-document RAG model from a general retrieve-then-prompt pipeline, supervised tool-use training from inference-time orchestration, and textual feedback memory from gradient-based reinforcement learning. Published benchmark findings are historical and bounded by their experiments; do not reuse them as current leaderboard claims.

## 5. Architecture and page budget

| Component | Target pages |
|---|---:|
| Front matter, study guide, notation, contents | 18 |
| Chapters 1–15 | 466 |
| Appendices: mathematical and Python reference, reproducibility | 24 |
| Selected answers and solution sketches | 18 |
| Bibliography and index | 8 |
| **Working total** | **534** |

The binding constraint is 400–600 compiled pages for the student book. The solution supplement and downloaded library do not count. Recalibrate after two complete chapter builds. Aim initially for roughly 90,000–120,000 substantive words across the student book, recognizing that equations, figures, code, and exercises change page density. This is a content target, not a reason to repeat text. If short, deepen worked derivations, case analysis, and exercises. If long, move advanced extensions to the companion material.

| Ch. | Title | Pages | Prerequisites |
|---:|---|---:|---|
| 1 | Language Models as Engineered Systems | 26 | Introductory programming |
| 2 | Mathematical and Learning Foundations | 30 | 1; algebra |
| 3 | Text, Tokens, and Representations | 30 | 1–2 |
| 4 | Attention and Transformer Language Models | 38 | 2–3 |
| 5 | Training, Adaptation, and Alignment | 34 | 2–4 |
| 6 | Prompting, Decoding, and Reliable Interfaces | 28 | 1, 3–5 |
| 7 | Information Retrieval from First Principles | 30 | 2–3 |
| 8 | Dense Retrieval and Vector Search | 32 | 3–4, 7 |
| 9 | Building a Retrieval-Augmented System | 34 | 6–8 |
| 10 | Improving Retrieval and Evidence Use | 30 | 8–9 |
| 11 | Evaluating Language and Retrieval Systems | 32 | 2, 6–10 |
| 12 | Tools, State, and Agent Control | 34 | 6, 9, 11 |
| 13 | Planning, Memory, and Multi-Agent Systems | 32 | 11–12 |
| 14 | Security, Privacy, and Responsible Operation | 28 | 9–13 |
| 15 | An Integrated Knowledge-Assistant Project | 28 | 1–14 |

Exactly three parts, as requested in the updated objective: **Part I — Large Language Models (Chapters 1–6)**, including the necessary mathematical and representation foundations; **Part II — Retrieval-Augmented Generation (Chapters 7–11)**; **Part III — Agentic AI (Chapters 12–15)**. Each part has a substantive learning-route opener. Key concepts must include intuition, a concrete or numerical worked example, and a boundary case or common misunderstanding; definitions alone do not satisfy the teaching requirement.

## 6. Chapter specifications

### Chapter 1. Language Models as Engineered Systems

**Outcomes:** distinguish a language model from an application; explain next-token prediction; trace LLM, RAG, and agent data flow; specify a task and meaningful baseline.

Sections: a campus assistant's three tasks; a short history from counting to neural models; language modeling as conditional prediction; training versus inference; retrieval and external evidence; tools and action; the engineering contract; first evaluation and failure taxonomy.

**Anchor example:** the fictional Northbridge University assistant answers a library-hours question, supports its answer with a current document, and prepares a room reservation in a simulator. All institutions, policy dates, people, and records are synthetic.

**Worked work:** sequence probability, token-budget arithmetic, a four-case failure analysis, baseline comparison, and a concrete acceptance specification. **Lab:** inspect a fixed trace corpus and compute task outcomes without an API. **Sources:** SLP, GPT-3, RAG, ReAct. **Guardrail:** do not imply that fluent output proves understanding, truth, or authorization.

### Chapter 2. Mathematical and Learning Foundations

**Outcomes:** manipulate vectors and matrix shapes, calculate softmax and cross-entropy, apply a simple gradient update, reason about data splits and uncertainty.

Sections: notation and arrays; dot products and similarity; conditional probability and chain rule; log loss and entropy; derivatives and gradients; optimization and regularization; generalization and data leakage; uncertainty and numerical stability.

**Anchor example:** a three-token predictor with fully inspectable logits. **Worked work:** matrix multiplication, softmax stabilization, cross-entropy in nats, logistic gradient, and a train/test leakage example. **Lab:** train a tiny softmax classifier using NumPy and finite-difference checks. **Sources:** MML, UDL, SLP. **Guardrail:** introduce calculus locally; distinguish probability assigned to a token from probability that an answer is true.

### Chapter 3. Text, Tokens, and Representations

**Outcomes:** explain text normalization and tokenization; implement a small byte-pair merge procedure; calculate vector similarities; distinguish static, contextual, and sentence representations.

Sections: bytes, Unicode, and normalization; word, character, and subword units; byte-pair encoding; vocabulary and special tokens; embedding lookup; contextual representations and pooling; training representations; multilingual and domain effects.

**Anchor example:** library titles, course identifiers, and multilingual student queries. **Worked work:** token merges with deterministic ties, token budget comparison, embedding lookup, cosine calculation, and a negation counterexample. **Lab:** train and apply a toy tokenizer and inspect a small representation table. **Sources:** SLP, BERT, Sentence-BERT. **Guardrail:** a similarity score is neither a probability nor a truth test.

### Chapter 4. Attention and Transformer Language Models

**Outcomes:** compute masked scaled dot-product attention; trace tensor dimensions; explain residual connections, positional information, and autoregressive generation; estimate memory and computational costs.

Sections: context-dependent prediction; queries, keys, values; scaled attention; causal and padding masks; multiple heads; feed-forward and residual blocks; positional representations; decoder, encoder, and encoder-decoder models; output distributions; efficient inference and KV caches.

**Anchor example:** a four-token sentence whose attention is computed by hand and NumPy. **Worked work:** a complete attention matrix, masking, head concatenation, parameter counting, and cache memory calculation. **Lab:** implement a small deterministic decoder forward pass. **Sources:** Transformer, BERT, UDL. **Guardrail:** attention weights are computational coefficients, not a complete causal explanation; separate training parallelism from sequential generation.

### Chapter 5. Training, Adaptation, and Alignment

**Outcomes:** explain data curation and pretraining loss; compare continued pretraining, instruction tuning, retrieval, and low-rank adaptation; interpret preference-based training and its limits.

Sections: assembling and documenting data; next-token pretraining; compute and scaling; supervised instruction tuning; full fine-tuning and LoRA; preferences and reward models; RLHF and DPO intuition; catastrophic forgetting and evaluation; choosing an adaptation method.

**Anchor example:** adapting a campus response style while keeping policy facts in a retrievable corpus. **Worked work:** shifted training labels, trainable parameter counts, a low-rank matrix update, preference likelihood, and a resource estimate. **Lab:** fit a low-rank update to a synthetic matrix and compare losses and parameter counts. **Sources:** GPT-3, Chinchilla, InstructGPT, LoRA, DPO. **Guardrail:** preference alignment does not establish truth or comprehensive safety; no frontier pretraining required.

### Chapter 6. Prompting, Decoding, and Reliable Interfaces

**Outcomes:** design task prompts and demonstrations; calculate sampling choices; enforce output schemas; handle ambiguity, abstention, budgets, and malformed outputs.

Sections: context construction; instruction and example design; temperature, top-k, and top-p; reasoning tasks and verification; structured output; context budgets and summarization; robust request/response interfaces; prompt experiments.

**Anchor example:** transform a student request into a validated search request. **Worked work:** temperature redistribution, nucleus selection, a JSON validation failure, context budgeting, and paired prompt comparison. **Lab:** implement a sampler and typed response validator against fixed fixtures. **Sources:** GPT-3, SLP, Lost in the Middle. **Guardrail:** no prompt guarantees schema adherence or factual accuracy; runtime validation remains necessary.

### Chapter 7. Information Retrieval from First Principles

**Outcomes:** formulate information needs; build an inverted index; calculate TF-IDF and BM25; evaluate a ranked list; explain lexical strengths and weaknesses.

Sections: corpus, query, relevance; tokenization for search; inverted indexes; Boolean and ranked retrieval; term weighting; BM25 and length normalization; ranking evaluation; query interpretation and analysis.

**Anchor example:** find the correct campus room-booking policy among similar documents. **Worked work:** postings intersections, TF-IDF, BM25 with explicit conventions, precision/recall, reciprocal rank, and nDCG. **Lab:** build and evaluate a lexical retriever from scratch. **Sources:** neural-IR tutorial, BEIR, SLP. **Guardrail:** state every scoring convention and distinguish document relevance from answer correctness.

### Chapter 8. Dense Retrieval and Vector Search

**Outcomes:** compare dual and cross encoders; explain contrastive training; implement exact vector retrieval; describe approximate search and hybrid ranking tradeoffs.

Sections: semantic mismatch; dual-encoder representations; positives and hard negatives; vector metrics; exact search; approximate graph search; cross-encoder reranking; hybrid retrieval and rank fusion; index lifecycle.

**Anchor example:** match 'renew my loan' to 'extend a borrowing period' while preserving exact course codes. **Worked work:** contrastive loss, normalized inner-product equivalence, exact top-k, ANN recall, reciprocal-rank fusion, and storage calculation. **Lab:** exact dense retrieval and deterministic hybrid ranking on supplied toy embeddings. **Sources:** DPR, Sentence-BERT, HNSW, BEIR. **Guardrail:** toy embeddings demonstrate mechanics; no claim that they equal a pretrained encoder.

### Chapter 9. Building a Retrieval-Augmented System

**Outcomes:** design ingestion and chunking; preserve document provenance and permissions; assemble evidence; generate and validate cited answers; separate failures by stage.

Sections: RAG architectures and history; document ingestion; chunking and metadata; retrieval and context assembly; prompt contracts; citations and support; unanswerable questions; caching and updates; end-to-end tracing.

**Anchor example:** a versioned campus policy corpus with a superseded rule. **Worked work:** chunk boundaries, context selection, evidence-to-claim mapping, sequence-level latent-document probability, and a full pipeline trace. **Lab:** an offline retrieve-and-extract system with explicit source references, plus a documented interface for an optional real generator. **Sources:** RAG, FiD, RAG survey. **Guardrail:** the offline extractor is labeled accurately and is not represented as an LLM experiment.

### Chapter 10. Improving Retrieval and Evidence Use

**Outcomes:** diagnose baseline failures; choose retrieval and context interventions; design bounded iterative retrieval; compare long context, retrieval, and structured knowledge.

Sections: failure-driven improvement; query rewriting and expansion; decomposition and multi-hop retrieval; reranking and diversity; compression and context ordering; adaptive retrieval and Self-RAG; tables and graph evidence; long-context alternatives; ablations.

**Anchor example:** combine eligibility, opening hours, and room capacity from distinct documents. **Worked work:** rewrite drift, two-hop evidence paths, diversity selection, context packing, and a controlled ablation design. **Lab:** compare baseline, expansion, and diversity on fixed fixtures. **Sources:** RAG survey, Lost in the Middle, Self-RAG, FiD. **Guardrail:** improvement must be measured; reflection text is not a correctness certificate.

### Chapter 11. Evaluating Language and Retrieval Systems

**Outcomes:** define task-level metrics; create representative test sets; distinguish retrieval, generation, attribution, and system outcomes; quantify sampling uncertainty and judge reliability.

Sections: evaluation contracts; dataset creation and leakage; retrieval metrics; answer correctness and evidence support; abstention and calibration; model-based judges and human annotation; statistical comparisons; robustness, latency, and cost; reporting.

**Anchor example:** a held-out set with answerable, ambiguous, stale, and unauthorized requests. **Worked work:** confidence interval, paired outcomes, precision/coverage tradeoff, citation precision, judge confusion matrix, and latency quantiles. **Lab:** score fixed system outputs and bootstrap paired differences. **Sources:** BEIR, RAGAS, SWE-bench. **Guardrail:** automatic evaluators are measurements with errors; toy results remain explicitly synthetic.

### Chapter 12. Tools, State, and Agent Control

**Outcomes:** specify tool schemas; implement a bounded agent loop; separate proposals from authorized actions; recover from tool failure; test state transitions.

Sections: workflows and agents; state and observations; typed tools; propose/validate/execute; the control loop; authorization and confirmation; budgets and stopping; retries and idempotency; traces and tests.

**Anchor example:** a simulated room-reservation tool whose write action requires scoped approval. **Worked work:** a complete transition table, invalid arguments, duplicated calls, budget exhaustion, and a checked execution trace. **Lab:** a deterministic policy-driven controller with mocked tool results. **Sources:** ReAct, Toolformer, effective-agents article. **Guardrail:** the policy fixture isolates controller behavior and is not called a trained model; no external side effects are needed.

### Chapter 13. Planning, Memory, and Multi-Agent Systems

**Outcomes:** represent task dependencies; replan from observations; distinguish memory types; evaluate reflection; compare single and multiple agents under the same budget.

Sections: task decomposition; plans and search; feedback and verification; working and persistent memory; retrieval over memory; reflection and learning; multi-agent roles and protocols; coordination failures; budgeted comparisons.

**Anchor example:** prepare a study event using several policy checks and a simulated reservation. **Worked work:** dependency graph, plan repair, stale-memory failure, bounded search, and correlated-vote arithmetic. **Lab:** execute and repair a small task DAG with deterministic failures. **Sources:** Reflexion, ReAct, agent survey, SWE-bench. **Guardrail:** multiple correlated models do not create independent evidence; memory updates require provenance.

### Chapter 14. Security, Privacy, and Responsible Operation

**Outcomes:** construct a concrete threat model; explain prompt injection and data leakage; enforce permissions outside the model; design monitoring, human oversight, and accessible failure behavior.

Sections: assets and trust boundaries; direct and indirect injection; tool permissions; retrieval access control; privacy and retention; fairness and accessibility; reliability and incident response; responsible deployment decisions.

**Anchor example:** a malicious passage tries to turn a policy lookup into an unauthorized simulated booking. **Worked work:** trust-boundary diagram, pre-retrieval permission filter, output validation, a non-executing injection fixture, and an incident timeline. **Lab:** run adversarial fixtures against the controller and retriever. **Sources:** indirect-injection paper, InstructGPT, agent survey. **Guardrail:** defense in depth and residual risk; no universal sanitizer claim, no legal advice, no live exploitation.

### Chapter 15. An Integrated Knowledge-Assistant Project

**Outcomes:** build, evaluate, document, and demonstrate the full system; justify architecture and resource choices; conduct ablations and write a reproducible project report.

Sections: requirements and dataset; baseline systems; modular architecture; corpus and retrieval; evidence-aware answers; bounded agent actions; evaluation and error analysis; deployment simulation; project extensions and presentation.

**Anchor example:** the complete Northbridge assistant. **Worked work:** acceptance matrix, build manifest, full request trace, comparison table, error taxonomy, and a release decision using stated thresholds. **Lab:** a single offline command runs the pipeline, evaluations, and report. **Sources:** previous chapters and SWE-bench's execution-based evaluation example. **Guardrail:** published results are only actual runs; no fabricated API calls or human studies.

## 7. Repeated chapter pattern and assessment

Each chapter contains a motivating task, three to six learning outcomes, prerequisite reminders, original explanations, approximately five worked examples, two to four explanatory diagrams or tables, at least one failure case, a lab, about twenty exercises, reading notes, and a connected summary. Counts are approximate pedagogical targets, not a reason to add filler.

Plan **300 exercises** with stable labels. Mix fluency, explanation, derivation, debugging, and design. Mark core versus challenge and connect challenges to already supplied prerequisites. Provide three selected worked answers per chapter in the student book and all exercise solution sketches in a separate companion. A design exercise can have a rubric or example answer; do not pretend an open question has one numerical answer.

Every lab must run offline on a normal laptop by default. Use Python and NumPy, small synthetic datasets, and deterministic fixtures. Optional model-backed extensions may require separately installed models, compute, credentials, and permissions; these are clearly separated from tested core labs. Do not download enormous model weights merely to illustrate a concept. Report actual run commands, environment, seeds, and outputs.

## 8. Running project and data contract

The fictional Northbridge campus corpus is original, synthetic, and small enough to inspect. Store document IDs, versions, effective dates, authority, visibility, titles, and text. Include policy changes, ambiguous terms, negative cases, and safe injection strings as quoted test data. Keep ground-truth answers separate from retriever input. Partition development and test requests explicitly and prevent test-driven tuning.

The architecture has separate tokenization, lexical retrieval, vector scoring, context assembly, answer production, evidence checking, tool validation, state transition, and evaluation modules. Make source versions and intermediate artifacts visible. A reservation simulator writes only within a temporary local test state; it cannot contact a real booking system.

## 9. Notation and reproducibility conventions

| Concept | Convention |
|---|---|
| Token sequence | x_1, …, x_T; vocabulary V, size \|V\| |
| Model | p_theta; theta are trainable parameters |
| Matrix representation | sequence rows; H has shape T × d |
| Attention | Q=T × d_k, K=S × d_k, V_mat=S × d_v; avoid confusing value matrix with vocabulary |
| Loss and logs | mean negative log likelihood; natural logs and nats unless stated |
| Retrieval | query q, document/passage d_i, corpus D, score s(q,d_i) |
| Ranked lists | k is a stated cutoff; rank starts at 1 |
| Agent | state s_t, proposed action a_t, observation o_t; policy pi |
| Evaluation | sample size n; define denominator and treatment of abstentions |

Use semantic labels and references, not hard-coded chapter or equation numbers. Define local overloaded symbols. Numerical toy values are labeled synthetic. Cite original sources for named methods; distinguish evidence from inference. Pseudocode is language-independent; executable code has a stable path and direct run command.

## 10. Source layout and build

```text
PLAN.md                          curriculum and production decisions
PROGRESS.md                      honest current completion, actual pages, next steps
README.md                        entry points and reproducible commands
book/main.tex                    full student book
book/preamble.tex                layout, notation, environments
book/chapters/chNN/               chapter and section files
book/frontmatter/                preface, study routes, notation
book/appendices/                  refreshers and reproducibility reference
book/solutions/                  full solution sketches, separate build
book/figures/                    original diagrams and plot assets
book/bibliography/               version-aware BibTeX
code/                            offline labs and integrated project
data/                            synthetic corpus, queries, fixtures
scripts/                         collection, build, checks, rendering
references/                      local-only research collection and source notes
audit/                           checks, numerical evidence, layout and review records
build/                           disposable LaTeX intermediates
output/pdf/                      stable deliverable PDFs
```

Keep prose in editable source files, not inside opaque generation scripts. Build a working PDF from completed material while drafting; do not label a skeleton as a finished book. Store chapter status explicitly. Add content sequentially and use the source map to check dependencies. Preserve a clean source package excluding downloaded third-party material and local environments.

## 11. Milestones and completion gates

1. **Research:** 20–30 successfully downloaded documents, valid PDFs/HTML, checksums, source notes, topic coverage, and example-book design record.
2. **Architecture:** this plan, chapter specifications, notation, source layout, build commands, and an honest progress ledger.
3. **Pilot:** Chapters 1–2 with exercises, solutions, code, original figures, compiled layout, and realistic page-density calibration.
4. **Foundations and models:** Chapters 3–6 with verified toy calculations and CPU labs.
5. **Retrieval and evaluation:** Chapters 7–11 with an executable corpus and clear component versus end-to-end metrics.
6. **Agents and deployment:** Chapters 12–15 with bounded controllers, simulation, adversarial fixtures, and integrated evaluation.
7. **Whole-book revision:** cross-reference, bibliography, notation, prerequisites, numerical correctness, solution consistency, redundancy, and teaching flow.
8. **Production:** student PDF of 400–600 pages, solution supplement, source package, runnable labs, complete checks, rendered-page inspection, and candid first-draft limitations.

Validation includes successful clean LaTeX builds; no undefined references/citations, duplicate labels, or unfinished markers in the delivered manuscript; numerical checks of examples; tests of meaningful controller/retrieval invariants; execution of every core lab; and visual inspection of chapter openings, equations, code, tables, and figures. Scan the entire PDF for content outside page bounds and inspect all flagged pages. Inspect contact sheets across every page and record the actual coverage. Automated checks do not prove pedagogical quality or factual completeness.

Do not finish the goal merely because the scaffold compiles or the page target appears in this plan. Mark it complete only when all requested artifacts exist and the actual length and completeness checks pass.
