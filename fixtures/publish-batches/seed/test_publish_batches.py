import unittest
from publish_batches import publish_batches


class PublishBatchesTests(unittest.TestCase):
    def test_one_destination(self):
        self.assertEqual(publish_batches([("a", 1), ("a", 2)]), [("a", [1, 2])])
