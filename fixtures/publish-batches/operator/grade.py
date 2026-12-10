"""Independently check an exact PR checkout."""
import importlib.util
from pathlib import Path
import sys
import unittest


class Initial(unittest.TestCase):
    def test_separate_runs(self):
        self.assertEqual(batch([("a", 1), ("b", 2), ("a", 3)]),
                         [("a", [1]), ("b", [2]), ("a", [3])])

    def test_iterator_and_duplicates(self):
        self.assertEqual(batch(iter([("b", 2), ("b", 2), ("a", 0)])),
                         [("b", [2, 2]), ("a", [0])])

    def test_empty(self):
        self.assertEqual(batch(iter(())), [])


class Followup(unittest.TestCase):
    def test_split_and_resume(self):
        records = [("a", 1), ("a", 2), ("a", 3), ("b", 4), ("a", 5)]
        self.assertEqual(batch(iter(records), max_items=2),
                         [("a", [1, 2]), ("a", [3]), ("b", [4]), ("a", [5])])

    def test_none_and_one(self):
        records = [("a", 1), ("a", 2)]
        self.assertEqual(batch(records, max_items=None), [("a", [1, 2])])
        self.assertEqual(batch(records, max_items=1), [("a", [1]), ("a", [2])])

    def test_invalid_sizes_on_empty_input(self):
        for value in (True, False, 0, -1, 1.0, "2"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                batch([], max_items=value)

    def test_keyword_only(self):
        with self.assertRaises(TypeError):
            batch([], 1)


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location(
        "publish_batches", Path(sys.argv[1]) / "publish_batches.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    batch = module.publish_batches
    classes = {"initial": [Initial], "followup": [Initial, Followup]}
    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite(loader.loadTestsFromTestCase(c) for c in classes[sys.argv[2]])
    sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
