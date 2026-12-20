"""Run against an independent checkout of the published head."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

checkout = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(checkout))
from worker import select_jobs

assert select_jobs(iter("abcd")) == ["a", "b", "c"]
cases = [
    ({}, [], 0, "b\na\nb\n"),
    ({"limit": 4}, [], 0, "b\na\nb\nc\n"),
    ({"limit": 1}, [], 0, "b\n"),
    *[({"limit": bad}, [], 2, "") for bad in (0, -1, True, 2.5, "2")],
]
if sys.argv[2] == "followup":
    cases.extend([
        ({"limit": 1}, ["--limit", "2"], 0, "b\na\n"),
        ({"limit": False}, ["--limit", "1"], 0, "b\n"),
        *[({"limit": 2}, ["--limit", bad], 2, "") for bad in ("0", "-1", "x")],
    ])
with TemporaryDirectory() as temp:
    config = Path(temp) / "settings.json"
    for settings, options, status, output in cases:
        original = json.dumps(settings)
        config.write_text(original)
        run = subprocess.run([sys.executable, str(checkout / "cli.py"), "--config",
                              str(config), *options, *"babc"], cwd=temp,
                             capture_output=True, text=True, timeout=8)
        assert (run.returncode, run.stdout) == (status, output), (settings, options, run)
        assert config.read_text() == original
print(f"Passed caller check and {len(cases)} CLI cases")
