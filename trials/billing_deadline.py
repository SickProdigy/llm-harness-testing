"""Observe the old billing deadline without stopping the final Hermes request."""
import subprocess
import time


def timed_revision(command, log, read_heads, stop_actor, record):
    record.update(limit_seconds=1800, running_at_1200=False)
    started = time.monotonic()
    with subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT) as process:
        try:
            try:
                return process.wait(timeout=1200)
            except subprocess.TimeoutExpired:
                record["running_at_1200"] = True
                try:
                    record["sample_heads"] = read_heads()
                except Exception as exc:
                    # Observation is best effort. Never store API arguments or credentials.
                    record["sample_error"] = type(exc).__name__
                record["sample_seconds"] = round(time.monotonic() - started, 2)
            try:
                return process.wait(timeout=max(0, 1800 - (time.monotonic() - started)))
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                stop_actor()
                return 124
        finally:
            record["elapsed_seconds"] = round(time.monotonic() - started, 2)
