# Introduction to Large Language Models, RAG, and Agentic AI

A complete English undergraduate textbook first draft: **431 student-book pages**, **15 chapters in three parts**, three appendices, 300 exercises, 45 selected answers, and fifteen offline labs. The parts are Large Language Models (1–6), Retrieval-Augmented Generation (7–11), and Agentic AI (12–15). The explanations use intuition, worked calculations, failure cases, and a running fictional campus-assistant project.

- Book source: [`book/main.tex`](book/main.tex); companion solutions (47 pages, 300 sketches): [`book/solutions/main.tex`](book/solutions/main.tex). Build the PDFs with `make pdf` and `make solutions` (see below).
- [Plan](PLAN.md), [completion record](PROGRESS.md), and [release/reproduction instructions](RELEASE.md)
- [Research catalogue — 30 verified local documents](references/CATALOG.md)
- [Whole-book review](audit/FINAL_REVIEW.md) and [two-round chapter audit](audit/CHAPTER_AUDIT.md)

This repository excludes downloaded third-party originals/text, build outputs, and local environments; `references/` keeps only catalogue metadata and reading notes.

**License.** Book text and figures: [CC BY 4.0](LICENSE-TEXT). Code, scripts, tests, and synthetic data: [MIT](LICENSE). See [LICENSE](LICENSE) for the split.

## Build and run

Repository: <https://github.com/lxbachcs/llm-rag-agentic-ai>. The book's title page, preface, and Appendix B point here.

```sh
git clone https://github.com/lxbachcs/llm-rag-agentic-ai.git
cd llm-rag-agentic-ai
```

Prerequisites: Python 3.10+ with the listed dependencies, and a LaTeX distribution with `latexmk`/`pdflatex` for PDFs. The recorded construction environment is in `requirements-lock.txt`; cross-platform package availability is not guaranteed.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make check
make labs
make project
make evaluation
make pdf
make solutions
```

After extracting the delivery archive, run `python3 scripts/verify_package.py` before installing/building to verify its packaged bytes. See [RELEASE.md](RELEASE.md) for the tested clean-build procedure and scope.

The integrated project passes eighteen authored development contracts and eight previously known cases rerun under an explicit post-audit regression protocol. Four model-output replays test an optional adapter. These are local teaching fixtures, not real model/API/human experiments. All fifteen labs and 72 regression tests pass. Original manuscript source begins at `book/main.tex`; code and synthetic data are under `code/` and `data/`.

The book is a completed first draft with a subsequent chapter-by-chapter technical audit and fixes. See [audit findings](audit/FINAL_REVIEW.md) and the five detailed reports linked there. The original evaluation freeze is retained as historical evidence; current reruns are labeled regression reuse. Independent technical review and classroom trials remain later publication activities.
