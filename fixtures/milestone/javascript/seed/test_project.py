import unittest, subprocess, tempfile, pathlib, sys

class Project(unittest.TestCase):
    def test_original(self):
        subprocess.run(["node", "-e", "require('node:assert/strict').deepEqual(require('./shipments').group([]), [])"], check=True)
