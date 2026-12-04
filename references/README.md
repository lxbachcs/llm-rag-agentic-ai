# Local research collection

Start with [CATALOG.md](CATALOG.md), [COVERAGE.md](COVERAGE.md), and the selected-reading notes. `manifest.json` records the downloaded objects and checksums. The collection contains author-hosted books, author-deposited papers, and official documentation; no paywall was bypassed.

Downloaded PDFs, HTML snapshots, and full text are for local research. Public access is not a blanket republication license. Preserve source notices and exclude `originals/` and `text/` from manuscript source deliveries. The new manuscript uses original exposition, diagrams, exercises, and synthetic data.

The Stanford *Introduction to Information Retrieval* site was researched but its PDF host refused the connection; it is not counted as downloaded. The downloaded Mitra–Craswell tutorial supports the lexical/neural retrieval bridge. Planning reviews inspect contents, abstracts, and selected passages; they are not full-paper audits.

Reproduce or resume downloads with `.venv/bin/python scripts/collect_references.py`; then run `.venv/bin/python scripts/catalog_references.py`. Existing verified downloads are retained. Check the manifest before assuming a newly requested download succeeded.
