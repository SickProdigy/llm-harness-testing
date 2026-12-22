import unittest, subprocess, tempfile, pathlib, sys

class Project(unittest.TestCase):
    def test_original(self):
        from roster import unique_names
        self.assertEqual(unique_names(["b", "a"]), ["b", "a"])
