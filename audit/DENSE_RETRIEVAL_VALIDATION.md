# Initial validation: Chapters 1–8

Date: 2026-12-03. This records a partial construction checkpoint, not completion of the full book or independent review.

## Current artifacts

The student manuscript has **211 actual pages**, at 7.5 × 9.25 inches with 11-point main text. The eight chapters occupy **195 pages**: 22, 27, 23, 27, 27, 24, 24, and 21 respectively. The remaining pages are front matter, two substantive part openers, bibliography, and index. The separate solutions PDF has **26 pages**, covering all **160 exercises**. Chapter 9's corpus and baseline implementation are prepared, but its prose is not yet drafted.

The curriculum remains fifteen chapters in exactly three parts: LLMs (1–6), RAG (7–11), and Agentic AI (12–15). The third opener will become active before Chapter 12. The final student manuscript must still reach 400–600 actual pages through substantive content.

## Sources and technical scope

The local research collection remains **30 verified downloads**. Selected local passages from DPR, Sentence-BERT, HNSW, and related retrieval sources informed Chapter 8. The original reciprocal-rank-fusion paper was also consulted through its public author copy and publisher metadata. Its citation is maintained in `book/bibliography/additional.bib`, with provenance in `references/WEB_SOURCES.md`; it was not added as a thirty-first local download. The structural checker now gathers keys from all bibliography files. Source consultation is selective, not a full-source audit.

Chapter 8 connects query/passage encoders, contrastive training, false negatives, similarity geometry, exact search, approximate graph traversal, reranking, rank fusion, and index lifecycle. It distinguishes metric compatibility from mere vector-width compatibility, approximate-search recall from relevance recall, and reranker quality from candidate coverage. The hand-authored graph traversal is explicitly not an implementation of HNSW. The chapter's vectors are authored examples, not measured representations from a trained encoder.

## Checks and actual runs

`make check` passes: 30 verified source hashes, 89 active TeX files, eight chapters, 160 exercises, no structural issues, and **29 passing tests**. These are partial-construction checks, not a final-release gate. All eight chapter labs ran successfully and are recorded in `audit/lab-runs.json`.

The new vector lab (`audit/ch08-dense.json`) reproduces these values:

- Exact cosine ranking: V1, V2, V6, V5, V3, V4, with leading scores approximately 0.995037, 0.976187, and 0.8.
- Lexical retrieval returns V1 and V6; the dense top three are V1, V2, V6. Reciprocal-rank fusion with c=10 ranks V1, V6, V2. With the declared relevant set {V1,V2}, this deliberately worsens recall@2 from 1 to 0.5. It does not assert that hybrid retrieval always helps.
- A separate fusion example ranks A, B, C, D with scores approximately 0.174242, 0.167832, 0.083333, 0.076923.
- Unit-vector squared distance matches 2−2 cosine to a maximum absolute error of approximately 2.58e−16 in this fixture.
- Scores (2,1,0), positive index zero, and temperature one yield contrastive loss 0.4076059644, probabilities (0.665240956, 0.244728471, 0.090030573), and score gradients (−0.334759044, 0.244728471, 0.090030573). Tests check a numerical gradient and invariance to a common score shift.
- The graph with edges A–B–C–D and query distances 5,6,1,0.2 illustrates a local trap. One expansion returns A after two distance evaluations; three expansions return D after four evaluations. The latter examines all four points, so no speedup is claimed.
- One million 768-dimensional float32 vectors require 3,072,000,000 raw bytes before index and metadata overhead.

Exercise/solution arithmetic was checked during drafting, including additional-negative contrastive loss, rank-fusion order, storage, and the distinction between candidate and final-answer evaluation. This is author/assistant self-review rather than independent technical review.

## Chapter 9 implementation groundwork

`data/campus/documents.json` contains **twenty original synthetic documents and forty-one headed sections**, separate from downloaded research sources. It includes nonoverlapping historical/current student room rules, staff-only rules, room attributes, library and equipment rules, a dated holiday exception, deliberately absent personal records, and an untrusted community page. The latter contains an intentionally authored instruction-injection fixture; it is excluded from the official evidence path.

`code/campus_rag.py` validates version intervals, filters by effective date and trusted access/authority metadata before retrieval, preserves section character offsets when chunking, retrieves using BM25, packs whole evidence blocks within a whitespace-word budget, and extracts only explicitly supported typed answer forms. Evidence labels count toward that word budget; it is not a model-token budget. The baseline records source hashes and citation spans, and abstains when no supported answer is selected, the question type is unsupported, or extracted answers conflict. Its prompt-rendering helper does not call a real model.

The ten declared request fixtures produce the expected **seven extracts and three abstentions**. Tests cover the version boundary, staff restrictions, community-page exclusion, exact chunk offsets and overlap, whole-block evidence budgeting, and rejection of altered claims, hashes, and chunk identifiers. Zero evidence budget causes abstention even when retrieval produced candidates. The complete bootstrap trace is `audit/campus-rag-bootstrap.json`.

These are authored fixture outcomes, not an accuracy estimate. Intent and audience are typed inputs; this implementation is not a general question-understanding system. Exact quotation verification establishes text provenance under the selected metadata, not general paraphrase faithfulness or source truth. Effective dates describe rule validity; the corpus does not model publication or historical availability timestamps. The integrated reservation action project remains to be implemented in later chapters.

## Layout review

New student contact sheets 16–18 were visually inspected, covering physical pages 181–211, including Chapter 8 and the updated bibliography/index. Selected details were inspected, including the approximate-search figure and explanations and the Chapter 8 solution opening. The solution contact sheet covering pages 25–26 was also inspected; earlier chapter ranges were covered by previous milestone reviews. Mechanical scans find no text blocks outside physical page bounds in either current PDF. Current student and solution LaTeX logs have no overfull boxes, unresolved references/citations, or warnings. These checks do not prove every page's pedagogical quality.

The graph figure uses schematic positions and labels that distinguish its distances from drawing coordinates. Its caption makes this explicit. No blank-page padding or typography reduction was used to increase length. Final page counts and hashes for this checkpoint are in `audit/milestone-ch08.json`; earlier milestone reports retain their historical counts.

## Remaining work

Draft Chapters 9–15, add appendices, selected student answers and reading routes, finish the integrated offline project and index, and perform whole-book technical, pedagogical, exercise/solution, code, and layout checks. Prepare a clean source package excluding the local environment and third-party source copies. The goal remains active; **211 student pages and eight drafted chapters are not the requested complete book**.
