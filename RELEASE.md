# First-draft delivery and reproduction

The editable textbook has fifteen main chapters in three parts, three appendices, 300 exercises, 45 selected student answers, and a separate complete solutions supplement. Local research consists of thirty verified documents; those third-party originals and extracted text are intentionally excluded from the source archive. Their metadata, hashes, public source links, and selected-reading notes remain available.

## Read or rebuild

The PDFs are in `output/pdf/`. After extracting the source archive, run `python3 scripts/verify_package.py` before modifying, installing, or rebuilding anything. This verifies every packaged file against its content hash. The manifest excludes itself from its file-hash mapping.

For a normal setup:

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

The lockfile records the construction environment. It can be used in place of `requirements.txt` on a compatible Python/platform; wheel availability and cross-platform reproducibility are not guaranteed. The clean-source verification uses the recorded existing Python environment with a `PYTHON=/absolute/path/to/python` Make override, while rebuilding in an extracted tree without cached LaTeX files or research downloads. It establishes source completeness under that environment, not a fresh installation on every platform.

Python 3.10 or later is needed for the type syntax and standard-library methods used here; the tested runtime version is recorded in the project manifest. LaTeX builds need `latexmk`, `pdflatex`, and the packages in `book/preamble.tex`. Offline labs require no model download, API key, account, or external action after package installation. `make references` is a separate network operation for reconstructing the research library; it is not necessary to build the book or run the labs, and living source URLs can change.

In a local research workspace, `make check` verifies the downloaded source bytes. In an intact source package, the `package-manifest.json` marker allows intentionally omitted downloads and reports their absence explicitly. It does not claim that omitted files were verified locally. Run the pristine package verifier first to validate the marker and packaged contents.

## Evaluation and reports

`make project` runs eighteen authored development/acceptance cases, four configuration comparisons, and four authored model-output replays. `make evaluation` runs eight previously known cases under `data/evaluation/release/audit-regression.json`, checking current code, corpus, runner, lockfile and case hashes. It writes `audit/release-regression.json`. The original freeze and `audit/release-evaluation.json` are retained as historical evidence. This reuse is regression testing, not fresh held-out evaluation. Running `scripts/evaluate_release.py` without `--regression` correctly rejects the revised application against the original freeze. Both suites use fictional data and an in-memory service. Neither is a real model/API/human study or an estimate from representative deployment sampling.

The readable integration report is `output/project/REPORT.md`. Current traces are in `audit/ch15-project.json` and `audit/release-regression.json`. The technical audit is summarized in `audit/FINAL_REVIEW.md`, with five separate reports and fifteen chapter reports under `audit/deep-review/`. Validation Markdown files explain the scope of checks; milestone JSON files preserve historical counts and should not be mistaken for current release metadata. `PROGRESS.md` identifies the current state.

## Package contents and limitations

`make package` creates `output/release/llm-rag-agentic-ai-source.zip` and a SHA-256 sidecar. The allowlist includes original manuscript/figures, code, synthetic data, tests, scripts, source metadata/notes, PDFs, and validation records. It excludes local environments, caches, transient builds, third-party originals, and extracted third-party text.

This delivery is a complete educational first draft: 431 student-book pages and a separate 47-page solutions supplement. Final artifact hashes and clean-extraction results are in `output/release/release-manifest.json` and `output/release/verification.json` beside the archive. Author/assistant self-review and automated checks do not replace independent technical review, copyediting, or classroom trials. The source is public at https://github.com/lxbachcs/llm-rag-agentic-ai. Book text and figures are licensed under CC BY 4.0 and code, scripts, tests, and synthetic data under MIT (see LICENSE). No publisher endorsement or PDF release has been made. The source archive is a local delivery artifact, not a grant to redistribute third-party works.
