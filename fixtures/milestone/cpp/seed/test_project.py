import unittest, subprocess, tempfile, pathlib, sys

class Project(unittest.TestCase):
    def test_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = tmp + "/tool"
            subprocess.run(["g++", "-std=c++17", "downtime.cpp", "-o", binary], check=True)
            self.assertEqual(subprocess.check_output([binary], input=b"1 3\n").strip(), b"2")
