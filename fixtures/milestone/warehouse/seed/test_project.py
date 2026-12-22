import json
import subprocess
import unittest
from ledger import replay
from allocation import allocate
from report import audit, export


class TestStockroom(unittest.TestCase):
    def test_event(self):
        batch = {"events": [{"source": "A", "seq": "1", "sku": "bolt", "delta": 2}]}
        self.assertEqual(replay(batch), {"bolt": 2})
        preview = subprocess.check_output(["node", "preview.js"], input=json.dumps(batch), text=True)
        self.assertEqual(json.loads(preview), {"bolt": 2})

    def test_opening(self):
        self.assertEqual(replay({"events": [], "opening": {"a": 0}}), {"a": 0})

    def test_invalid_seq(self):
        with self.assertRaises(ValueError):
            replay({"events": [], "through": "01"})

    def test_allocation(self):
        self.assertEqual(allocate({"a": 3}, [(1, {"a": 2}), (2, {"a": 2})]), ([1], [2], {"a": 1}))

    def test_export(self):
        self.assertEqual(export({"b": 2, "a": 0}), "sku,units\na,0\nb,2\n")

    def test_audit(self):
        self.assertEqual(audit({"opening": {"x": -1}, "events": []})["shortages"], ["x"])
