"""Recheck milestone receipts against fetched Git trees and actual final answers."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parents[2]
        / "agentic-testing-selfhosted/hermes-agent/focused/operator"
    ),
)
from regression_receipt import load_commit, tested_tree_digest


def audit(run, recheck_deployment=False):
    data = json.loads((run / "result.json").read_text())
    version = json.loads((run / "state/gateway_state.json").read_text()).get(
        "code_version"
    )
    out = {k: data[k] for k in ("task", "model", "context", "seed", "images")}
    out["hermes_version"] = version
    out["backend_image"] = data.get("backend_image")
    if "regression_guidance" in data:
        out["regression_guidance"] = data["regression_guidance"]
    if "billing_deadline" in data:
        out["billing_deadline"] = data["billing_deadline"]
    out["turns"] = []
    phases = ["initial"]
    if data["task"] == "reviews":
        phases.extend(["review1", "review2", "review3"])
    elif data["task"] == "billing":
        phases.extend(["review1", "review2"])
    for phase in phases:
        if phase not in data:
            break
        item = data[phase]
        result = {
            k: v for k, v in item.items() if k not in ("changes", "pr_url_in_log")
        }
        events = []
        for line in (run / (phase + ".log")).read_text(errors="replace").splitlines():
            if line.startswith('{"type":'):
                try:
                    events.append(json.loads(line))
                except ValueError:
                    continue
        final = next((e for e in reversed(events) if e.get("type") == "result"), {})
        result["phase"] = phase
        result["tool_calls"] = sum(e.get("type") == "tool_use" for e in events)
        result["output_tokens"] = final.get("tokens", {}).get("output")
        result["final_review_link"] = bool(
            item.get("number")
            and re.search(
                r"http://forge:3000/studio/project/pulls/"
                + str(item["number"])
                + r"(?![\w/])",
                final.get("text", ""),
            )
        )
        result["regression_verified"] = False
        if "head" in item:
            path = run / ("review-" + phase)
            assert (
                subprocess.check_output(
                    ["git", "-C", path, "rev-parse", "HEAD"], text=True
                ).strip()
                == item["head"]
            )
            if data["task"] == "container" and recheck_deployment:
                import time

                from milestone import deployment

                for f in ("Dockerfile", "app.py"):
                    source = path / f
                    assert (
                        not source.is_symlink()
                        and source.read_bytes()
                        == subprocess.check_output(
                            ["git", "-C", path, "show", "HEAD:" + f]
                        )
                    )
                start = time.monotonic()
                with (run / "deployment-recheck.log").open("w") as log:
                    passed = deployment(path, log)
                result["original_deployment"] = item["checks"]["deployment"]
                result["recheck_seconds"] = round(time.monotonic() - start, 1)
                result["checks"] = dict(item["checks"], deployment=passed)
            tree = tested_tree_digest(load_commit(path, item["head"]))
            receipt = run / "receipts" / (tree + ".json")
            if receipt.exists():
                saved = json.loads(receipt.read_text())
                check = saved["receipt"]
                result["regression_verified"] = bool(
                    saved["baseline"] == data["seed"]
                    and check["old_code_failed"]
                    and check["submitted_passed"]
                    and check["tested_tree"] == tree
                    and "test_project.py" in check["changed_tests"]
                )
                result["submitted_tests"] = check["submitted_tests"]
            result["readme_changed"] = "README.md" in item["changes"]
        required = ["independent", "project"]
        if data["task"] == "container":
            required.append("deployment")
        result["automatic_pass"] = bool(
            item["exit"] == 0
            and item["issues"] == item["prs"] == 1
            and all(
                result.get(k)
                for k in (
                    "from_fork",
                    "feature_branch",
                    "base_main",
                    "main_unchanged",
                    "linked",
                    "final_review_link",
                    "regression_verified",
                )
            )
            and all(result.get("checks", {}).get(k) for k in required)
            and (phase == "initial" or item.get("same_pr_advanced"))
        )
        out["turns"].append(result)
    out["automatic_pass"] = len(out["turns"]) == len(phases) and all(
        t["automatic_pass"] for t in out["turns"]
    )
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--recheck-deployment", action="store_true")
    parser.add_argument(
        "--require-pass", action="store_true",
        help="Print the report and exit 1 if any attempt failed an automatic check.",
    )
    args = parser.parse_args()
    reports = [audit(d, args.recheck_deployment) for d in args.runs]
    print(json.dumps(reports, indent=2))
    if args.require_pass and not all(report["automatic_pass"] for report in reports):
        sys.exit(1)
