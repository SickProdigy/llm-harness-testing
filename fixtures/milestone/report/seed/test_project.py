import unittest, subprocess, tempfile, pathlib, sys

class Project(unittest.TestCase):
    def test_original(self):
        self.assertTrue(pathlib.Path("README.md").is_file())
