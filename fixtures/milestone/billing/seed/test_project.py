import json
import subprocess
import unittest

from invoice import quote


class BillingTests(unittest.TestCase):
    def test_basic(self):
        order = {"lines": [{"sku": "kit", "qty": 1}]}
        expected = {"items": 999, "freight": 499, "total": 1498, "lines": 1}
        self.assertEqual(quote(order), expected)
        preview = subprocess.check_output(["node", "preview.js"], input=json.dumps(order), text=True)
        self.assertEqual(json.loads(preview), expected)

    def test_bulk(self):
        self.assertEqual(quote({"lines": [{"sku": "pin", "qty": 10}]})["items"], 830)

    def test_bad_qty(self):
        with self.assertRaises(ValueError):
            quote({"lines": [{"sku": "KIT", "qty": True}]})
