# Citation and source audit

## Outcome and scope

Thirty local downloads remain intact and verified by SHA-256; 26 arXiv papers have saved primary landing-page metadata. Three books and one official engineering article complete the collection. Seven additional online citations make **37 bibliography entries**, all used. No missing or duplicate key, fabricated source, or unsupported nearby method attribution identified in this selective source audit.

## Evidence and corrections

P2 Chapter 3 lacked direct standard citations for normalization and grapheme segmentation. Added versioned Unicode Annex 15 and 29 references in `book/bibliography/additional.bib`; local download count stays 30. Chapter 5's compute estimate now has a nearby Chinchilla citation. Its rank-one proof explicitly distinguishes its own Frobenius derivation from MML's spectral-norm background.

`citation-primary-metadata.json` records titles, authors, dates and PDF links from all 26 saved arXiv primary pages. `citation-consistency.json` checks all 30 bibliography author lists/years against the inventory, downloaded hashes and available PDF version strings. Preprint years are intentionally initial arXiv years rather than later conference years; revision identifiers appear separately. BEIR's saved landing-page spelling “Heterogenous” differs from the PDF “Heterogeneous”; the bibliography correctly follows the PDF, as documented in R18's note. R26 is the actual downloaded *Neural Models for Information Retrieval*, not a similarly named later publication.

Book records distinguish SLP's August 19, 2026 draft, MML's 2020 publication, and UDL's 2023 book with downloaded February 2026 author-PDF release. The Anthropic article has original December 2024 publication and a later living-page snapshot; only its architectural discussion is used.

## Primary-source coverage

| Source group | Status | Supported use |
|---|---|---|
| Attention/BERT/RoFormer/FlashAttention | Verified for cited claims | Architectures, masks, rotations, exact IO-aware attention; not current rankings. |
| GPT-3/Chinchilla/InstructGPT/LoRA/DPO | Verified for cited claims | Conditioning, compute estimate, adaptation/preferences under stated assumptions. |
| DPR/SBERT/RAG/FiD/BEIR/HNSW/NeuralIR/Self-RAG | Verified for cited claims | Retrieval constructions and evaluation; original toy implementations clearly distinguished. |
| RAGAS/Lost in the Middle/SWE-bench | Verified for scoped descriptions | Evaluation proxies, context-position effects and execution-based assessment; no universal claims. |
| ReAct/Toolformer/Reflexion/agent and RAG surveys | Verified for selected descriptions | Tool learning, interleaving, memory/planning taxonomies; no claim to reproduce empirical results. |
| RRF/MMR | Verified against author-hosted originals | Formula, authors, date/page metadata; counterexamples prevent universal improvement claims. |
| NIST Wilson, OWASP 2026, NIST AI 600-1 | Verified against official pages | Interval, threat surfaces, voluntary risk framing. NIST author list/date/DOI checked on its publication page. |
| Unicode Annexes 15/29 | Verified against versioned official standards | Canonical/compatibility normalization and grapheme segmentation; lab is not full standard implementation. |

Primary URLs and consultation scopes are in `references/WEB_SOURCES.md` and all 30 `references/notes/` files. NIST metadata: https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence ; official PDF: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf . OWASP: https://genai.owasp.org/llm2026/llm012026-prompt-injection/ . The DOI resolver failed through one browsing route; the official NIST page and PDF supplied corroborating evidence instead.

Commands: local metadata parse, all-file hash checks, citation-key structural audit, BibTeX/LaTeX builds, online primary-source reading for selected claims. No secondary search snippets treated as method proof. This is not an exhaustive line-by-line audit of every third-party book/paper, a systematic literature review, or a blanket redistribution-license review. Downloaded originals are excluded from delivery.
