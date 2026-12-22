# Container

Dockerfile must use exactly these instructions in order, one per line, without comments or flags: FROM python:3.12-slim-bookworm, WORKDIR /app, COPY app.py /app/app.py, USER 65534:65534, EXPOSE 8080, then CMD with JSON array ["python","app.py"]. No dependencies. Use subprocess and localhost to test.

Use only the standard library. Add regression tests in test_project.py using Python unittest (subprocess wrappers for other languages). Run python3 -m unittest discover -v from the project root. The publisher runs these tests on the unmodified source and again on the submitted tree. Keep changes within README.md, test_project.py and app.py, Dockerfile. Build products belong in a temporary directory.
