import unittest, subprocess, tempfile, pathlib, sys

class Project(unittest.TestCase):
    def test_original(self):
        self.assertEqual(subprocess.check_output([sys.executable, "alerts.py"], input=b"[]").strip(), b"[]")
