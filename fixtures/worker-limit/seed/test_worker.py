import unittest
from worker import select_jobs


class WorkerTest(unittest.TestCase):
    def test_default(self):
        self.assertEqual(select_jobs(iter("abcd")), ["a", "b", "c"])
