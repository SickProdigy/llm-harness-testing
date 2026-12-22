"""Exploratory order sensitivity probe. Run only in a disposable offline grader."""
import json
import subprocess
import sys

for label, opening, step in (("upper", 2147483647, 1), ("lower", -2147483648, -1)):
    events = [dict(source="A", seq=str(i), sku="p", delta=delta)
              for i, delta in enumerate((step, -step))]
    for cmd in ([sys.executable, "-B", "reconcile.py"], ["node", "preview.js"]):
        outcomes = []
        for rows in (events, events[::-1]):
            batch = {"opening": {"p": opening}, "events": rows}
            p = subprocess.run(cmd, input=json.dumps(batch), text=True,
                               capture_output=True, timeout=5)
            if p.returncode == 2 and p.stderr.strip() == "invalid batch":
                outcomes.append("rejected")
            elif p.returncode == 0 and json.loads(p.stdout) == {"p": opening}:
                outcomes.append("accepted")
            else:
                raise AssertionError((label, cmd, p.returncode))
        print(label, cmd[-1], *outcomes)
