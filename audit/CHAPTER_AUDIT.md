# Chapter audit: two rounds

This record covers two review rounds over all fifteen chapters, their solutions, the front matter, the appendices and the bibliography. The rounds came after the figure redesign. Each round checked six things:

- **Errors:** wrong numbers, claims or code references.
- **Ambiguity:** symbols used before they are defined, and wording with two readings.
- **Inconsistency:** text that disagrees with code, data, figures or other chapters.
- **Figures and tables:** captions that do not describe the plot, and rendering defects.
- **Citations:** keys that are missing or do not support their sentence.
- **Teaching:** missing intuition and notation that clashes.

## Method

- Each round split the book into five chapter groups (1–3, 4–6, 7–9, 10–12, 13–15) plus a front-matter and cross-chapter pass. Each reviewer could edit only its own files.
- Reviewers recomputed every worked number in the text, examples, tables and solutions. They checked the results against the lab code in `code/`, the data in `data/`, and the recorded outputs in `audit/*.json`.
- Round two re-read the round-one edits and repeated the full numerical check.
- Every figure was inspected in the rendered PDF. Figure defects went to a single owner, so that no two reviewers edited the same diagram.
- After each round, the book had to pass all of the following:
  - `scripts/check_book.py`: labels, references, citations and the count of 300 exercises.
  - `pytest`: 72 tests.
  - All fifteen labs.
  - A full `make pdf` and `make solutions`.

## Outcome

**Numbers.** Neither round found a wrong number in the text, tables, examples or solutions. Every worked value agrees with the lab outputs.

**Claims.** The rounds found the substantive errors below. Each one is fixed.

| Where | Problem | Fix |
|---|---|---|
| Ch 5, LoRA initialisation | The text said that starting from B = 0 "matches the original method". The book's row-vector B is the paper's A, so the book zeroes the opposite factor. | The swapped naming is now stated. The text explains that both choices give a zero product and leave one factor with a nonzero gradient. |
| Ch 13, repair example | Said "removes the six affected outputs". Only three of the six invalidated nodes had stored outputs. | Corrected to three. |
| Ch 13, memory recall | Said recall checks the *requested* date; the code checks the *submission* date. | Text matches the code. |
| Ch 14, threat model | Said the gateway supplies the allowed tool set. Trusted application code supplies it and the gateway enforces it. | Corrected. Figure 14.1 gained a "scope" arrow from the trusted context to the gateway. |
| Ch 14, tool checks | Said `send_http` "fails the allowlist". The recorded code is `unknown_tool`, so the mode check is never reached. The owner-argument rejection is also made by the gateway's parser (`invalid_schema`), not the service. | Both rewritten to match the recorded run. |
| Ch 14, evaluation | Event *P* clashed with the probability operator, giving P(P \| C). The chain rule was also tied to an unnecessary condition. | Event renamed *U*. Display written as P(E) = P(C∩U∩E) = P(C)P(U\|C)P(E\|C,U). |
| Ch 10, experiments | "Same complete-case count as the baseline" did not follow from the text. ENG-101 "induction" should be "orientation". | Rewritten against `audit/ch10-evidence.json`. |
| Ch 10 and Ch 12, budgets | Conflated a bound on the number of calls with termination. | Now separated: the count bounds calls, and termination also needs each call to return. |
| Ch 12, validation example | A capacity rejection was shown without approval; the service checks approval first. | Added "even with a matching approval". |
| Ch 15, figure 15.1 | Implied the model is always on the answer path, and that the gateway checks approval. | Box now reads "exact extractor or optional model excerpt". Gateway and service checks are separated. |
| Ch 2, geometry | Said scaling a vector makes a distance "grow"; it can also shrink. | Now "generally changes". |
| Ch 2, epigraph | Laplace quote attributed to *Théorie analytique* (1812). | *Essai philosophique sur les probabilités* (1814). |
| Ch 2, KL divergence | "Zero when the distributions agree" is too weak for the Ch 5 DPO argument. | Now "when, and only when". |

**Citations.** Every cited key exists and supports its sentence. Two primary sources were added and checked on arXiv:

- Holtzman et al. 2020 (`nucleus`), for top-p sampling.
- Kaplan et al. 2020 (`scalinglaws`), for C ≈ 6ND.

## Clarity and notation changes

Most of the edits fall in this category. By chapter group:

**Chapters 1–3**
- Defined each symbol before its first use: ¬R, the probability vector p in ℓ(p, y), and the triplet anchor.
- Finished the Bayes calculation (0.308).
- State the BPE tie rule exactly, including the step-2 tie.
- Turned the lab fixture changes into explicit field edits.
- Replaced hard-coded chapter numbers with `\ref`.

**Chapters 4–6**
- Explained √d_k scaling with an example: at d_k = 64, score gaps of 8 give a weight ratio of about 2981.
- Defined e_{x_t}, p_t, the ones vector **1**, and N = |𝒱| at each use.
- Explained where the 6 in 6ND comes from.
- Made the SFT batch notation consistent.
- Gave the sampling section its expected counts.

**Chapters 7–9**
- Defined N and rel_i at first use.
- Explained how graded labels become a binary relevant set.
- Wrote *p* for passages in Ch 8, because *d* is the vector width there.
- Renamed the chunk interval to [a, a′) and the citation span to [r, r′), so neither clashes with b or the stride s.
- Noted that the published RRF constant is 60.

**Chapters 10–12**
- Defined n_b in ECE and y_i in the Brier score, with a worked contrast for Brier.
- Renamed the reranking cost to C_rerank, so it no longer clashes with the search cost c_r.
- Removed b_t, which clashed with the interval start b.
- Updated the controller and loop captions to match the redrawn figures.

**Chapters 13–15**
- Explained why availability waits for the policy node.
- Explained that reachable nodes are the consumers of a node's output.
- Defined T_m and the pass-formula symbols.
- Made table captions define their columns: steps, calls and records.

**Front matter**
- `notation.tex` lists letters that carry a local meaning: N, d, s, b, B, X.

## Figures

Every figure was redrawn in the shared muted palette (`book/preamble.tex`, `code/figstyle.py`), and ten new concept figures were added. The audits then fixed these figure defects:

- **Fig 3.2:** dimension labels ran into each other.
- **Fig 6.2:** a cumulative-mass label sat too close to the axis.
- **Fig 7.2:** the legend sat on the k₁ + 1 limit line, and a marker label touched a curve.
- **Fig 8.2:** used bold q and p, while the text uses plain symbols.
- **Fig 11.1:** the annotation line crossed its own text. It is now a legend entry.
- **Fig 12.1:** the rejection edge skipped Update U, and its label sat on the arrow.
- **Fig 12.2:** the Verify→Stop edge did not cover failed checks.
- **Fig 13.1:** legend labels touched neighbouring swatches.
- **Fig 14.1:** the "proposal" label sat on the trusted-zone border.
- **Fig 15.1:** labels were cramped between boxes on the booking side.
- **Fig 2.2:** the legend said "held out" while the text says "evaluation".

## Deliberately left unchanged

- **Local symbol reuse:** these are each defined on the spot and covered by the notation page's note on local meanings.
  - *P* is a plan in §13.2 and a probability in §13.7.
  - *m* has three meanings in Ch 5 and two in Ch 13.
  - *s* is a retrieval score, an MMR similarity and controller state.
  - *R* is the relevant set in Ch 7 and the candidate list in Ch 9.
- **LoRA naming:** the code and figures keep the book's B/A names. The text explains the swap relative to the paper, because renaming would touch the code, the figures and the solutions.
- **Small inline tables:** the BM25 and TF-IDF score tables and the A/B outcome tables stay uncaptioned `center` blocks, the book's style for tables discussed right beside them.
- **Lab section titles:** "Laboratory:" (Ch 1–8) versus "Lab:" (Ch 9–15) is a style difference, not an error.
- **Bibliography years:** `hnsw` cites the 2016 arXiv version, not the 2018 TPAMI version.

## Front matter, appendices and cross-chapter pass

This pass covered the preface, the notation page, the study routes, the appendices and the bibliography. It also checked consistency between chapters.

**Repository**
- `make check` failed on a fresh clone. `references/originals/` is gitignored, so the integrity check reported the 30 omitted downloads as corrupt. `scripts/check_book.py` now treats a missing originals folder as intentionally excluded.

**Front matter**
- **Preface:**
  - The licence sentence now covers code, scripts, tests and synthetic data.
  - "Each lab is a single file" became "one entry point": the later labs import shared modules.
  - Removed an internal remark about the page target.
- **Notation page:**
  - Rows now match how the chapters actually use the symbols (q, d, 𝒟; s(q, d); e_t, s_t, a_t, o_t).
  - States that vectors are bold only in Chapters 2–4.
  - The reused-letters paragraph is complete for N, d, p, s, b, B, D and H.
- **Study routes:** no longer claims that Chapter 4 covers long-prompt use.

**Appendices**
- Appendix A's shape ledger is labelled as one self-attention head, with a note on the T_q × T_k case.
- All 45 selected answers were checked against the exercises and data. Answer 9.15 had a double negative; it now matches the solution file.

**Bibliography**
- All 39 entries are cited, with no duplicates.
- All 28 arXiv entries match the arXiv API: titles, authors, years and versions.
- Proper names are protected from lower-casing, such as Condorcet and the NIST framework title.

**Consistency between chapters**
- Ch 10 claimed it used Chapter 9's settings, but it uses a candidate depth of 8 and a 150-word budget (Chapter 9 uses 6 and 500). The text now says so.
- Ch 12 notes that Chapter 1's broad definition of an agent also covers rule-based controllers.
- "Operation key" is used consistently for the caller-supplied k after its single definition in §12.6.
- Chapter 1 now names "the Northbridge campus assistant" once.
- Ch 1 uses the same term as Ch 11, "task-success fraction".
- References are uniform:
  - `Equation~\ref` everywhere.
  - `\ref` for every chapter number.
  - "this chapter's lab" for self-references.
- The records now match the current state:
  - `PROGRESS.md`: page count and bibliography count.
  - `RELEASE.md`: licence and repository status.
  - `references/WEB_SOURCES.md`: the two new sources.

## Final state

- The book has 431 pages; the solutions supplement has 47.
- The build has 0 LaTeX warnings and 0 overfull boxes.
- `check_book.py` reports no issues, with 300 exercises.
- All 72 tests pass, and all fifteen labs pass.
