"""Run with python3 -B -m unittest discover -s trials."""
import subprocess
import unittest
from unittest.mock import Mock, patch

from billing_deadline import timed_revision


class DeadlineTest(unittest.TestCase):
    def run_case(self, exits, heads):
        record = {}
        stop = Mock()
        with patch("billing_deadline.subprocess.Popen") as launch, patch(
            "billing_deadline.time.monotonic", side_effect=[0, 1202, 1202, 1250]
        ):
            process = launch.return_value.__enter__.return_value
            process.wait.side_effect = exits
            code = timed_revision(["agent"], None, heads, stop, record)
        return code, process, stop, record

    def test_normal_return(self):
        heads = Mock()
        code, proc, stop, record = self.run_case([0], heads)
        self.assertEqual(code, 0)
        heads.assert_not_called()
        stop.assert_not_called()
        proc.wait.assert_called_once_with(timeout=1200)
        self.assertFalse(record["running_at_1200"])

    def test_grace_includes_probe_time(self):
        code, proc, stop, record = self.run_case(
            [subprocess.TimeoutExpired("agent", 1200), 0], lambda: ["commit"]
        )
        self.assertEqual(code, 0)
        proc.wait.assert_called_with(timeout=598)
        self.assertEqual(record["sample_heads"], ["commit"])
        stop.assert_not_called()

    def test_failed_probe_still_enforces_limit(self):
        code, proc, stop, record = self.run_case(
            [subprocess.TimeoutExpired("agent", 1200),
             subprocess.TimeoutExpired("agent", 598), -9],
            Mock(side_effect=RuntimeError("private")),
        )
        self.assertEqual(code, 124)
        proc.kill.assert_called_once()
        stop.assert_called_once()
        self.assertEqual(record["sample_error"], "RuntimeError")
        self.assertNotIn("private", str(record))
