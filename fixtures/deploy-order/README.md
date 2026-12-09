# Deployment-order workflow

Use a fresh upstream with an independent contributor on each arm. Load the identical seed commit, then send [the first request](initial.txt). After a reviewable PR is present, send [the follow-up](followup.txt) in the same session.

Only the files under `seed/` belong in the initial project. The [operator checks](operator/grade.py) run against the independently fetched review head. The seed passes its original project test and 1 of 5 initial independent checks. The operator reference passes 10 of 10 checks across both phases.

## December 9 comparison

- Stock Qwen3.6-27B IQ3_S on the live Tesla P100 llama.cpp instance, with a 65,536-token slot.
- OpenCode 2.5.0 with Git, Python and direct Gitea MCP. Hermes Agent 1.0.0 with its focused tools and checked workspace publisher. OpenHands uses the 1.19.1 Python agent server with terminal, file editing and Gitea MCP.
- Each arm has its own internal network and fresh forge. The actor sees the forge, Gitea MCP and the shared model endpoint. The same repository guidance goes to each arm. The publication mechanism is part of the harness comparison.
- Allow up to 20 minutes per request. Compare outcomes before elapsed time if a harness reaches its turn or time limit. Record operator intervention, actual PR link and fork ancestry, baseline preservation, project and independent tests, and the same-PR update.
