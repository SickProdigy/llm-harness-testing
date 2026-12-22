# Features

python3 alerts.py takes one JSON array on stdin. Records have team and severity strings and may contain other fields.

Use only the standard library. Add regression tests in test_project.py using Python unittest (subprocess wrappers for other languages). Run python3 -m unittest discover -v from the project root. The publisher runs these tests on the unmodified source and again on the submitted tree. Keep changes within README.md, test_project.py and alerts.py. Build products belong in a temporary directory.
