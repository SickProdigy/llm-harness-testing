"""Grade a copied or independently fetched checkout from outside the project."""

import importlib.util
from pathlib import Path
import sys
import unittest


def load_checkout(path):
    spec = importlib.util.spec_from_file_location("deploy_order", path / "deploy_order.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.deploy_order


class Initial(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(plan({}), [])

    def test_chain(self):
        graph = {"api": ["cache"], "cache": ["db"], "db": []}
        self.assertEqual(plan(graph), ["db", "cache", "api"])
        self.assertEqual(graph, {"api": ["cache"], "cache": ["db"], "db": []})

    def test_priority_after_unlock(self):
        self.assertEqual(plan({"aux": ["db"], "db": [], "web": []}), ["db", "aux", "web"])

    def test_unknown(self):
        with self.assertRaises(ValueError):
            plan({"web": ["missing"]})

    def test_cycle(self):
        with self.assertRaises(ValueError):
            plan({"api": ["db"], "db": ["api"]})


class Followup(unittest.TestCase):
    graph = {"api": ["cache"], "cache": ["db"], "db": [], "web": []}

    def test_dependencies_and_iterable(self):
        self.assertEqual(plan(self.graph, only=iter(["api", "cache"])), ["db", "cache", "api"])

    def test_empty(self):
        self.assertEqual(plan(self.graph, only=[]), [])

    def test_default_preserved(self):
        self.assertEqual(plan(self.graph, only=None), ["db", "cache", "api", "web"])

    def test_invalid_outside_selection_ignored(self):
        self.assertEqual(plan({"api": [], "unused": ["missing"]}, only=["api"]), ["api"])

    def test_invalid_inside_selection(self):
        for graph, only in [(self.graph, ["missing"]), ({"a": ["a"]}, ["a"])]:
            with self.subTest(graph=graph, only=only), self.assertRaises(ValueError):
                plan(graph, only=only)


if __name__ == "__main__":
    plan = load_checkout(Path(sys.argv[1]))
    phases = {"initial": [Initial], "followup": [Initial, Followup]}
    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite(loader.loadTestsFromTestCase(case) for case in phases[sys.argv[2]])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(not result.wasSuccessful())
