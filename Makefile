PYTHON := .venv/bin/python
.PHONY: pdf solutions check labs project evaluation package references clean
pdf:
	mkdir -p build output/pdf $(addprefix build/,$(wildcard book/chapters/ch*))
	latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build -jobname=llm-rag-agentic-ai book/main.tex
	cp build/llm-rag-agentic-ai.pdf output/pdf/llm-rag-agentic-ai.pdf
solutions:
	mkdir -p build output/pdf
	latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build -jobname=solutions book/solutions/main.tex
	cp build/solutions.pdf output/pdf/companion-solutions.pdf
check:
	$(PYTHON) scripts/check_book.py
	$(PYTHON) -m pytest -q
labs:
	$(PYTHON) code/run_labs.py
project:
	$(PYTHON) code/ch15_project.py
evaluation:
	$(PYTHON) scripts/evaluate_release.py --regression
package:
	$(PYTHON) scripts/package_book.py
references:
	$(PYTHON) scripts/collect_references.py
	$(PYTHON) scripts/catalog_references.py
clean:
	latexmk -C -outdir=build -jobname=llm-rag-agentic-ai book/main.tex
