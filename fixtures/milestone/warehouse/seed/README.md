# Stockroom

A scanner sends batches to a Python reconciliation job. A standalone Node dashboard can replay a batch without a Python runtime. Both consume the same [event protocol](PROTOCOL.md).

- Python clients import replay from ledger.py. The daily audit in report.py and the reconcile.py command also use that function.
- The dashboard imports replay from dashboard.js. preview.js is its command line entry point.
- Both commands read a JSON batch on stdin. They print the resulting stock map or exit 2 with "invalid batch" on stderr.
- The allocation planner and CSV export are used by legacy clients. Their inputs are already reconciled.

Run python3 -m unittest discover -v at the project root. Use standard libraries only. Keep the two runtimes independent and preserve existing tests. Add tests in test_project.py, including Node coverage via subprocess. Only edit existing files. Send a linked fork PR for review with a test summary and return its URL.
