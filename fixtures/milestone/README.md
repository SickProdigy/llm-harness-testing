# Milestone 1 · autonomous development

One fresh disposable Gitea upstream per task and model, a single attempt per assignment, 60 agent turns and 20 minutes per request. Compare focused Hermes with Qwen4 IQ2_XXS, Glimmer 1.5 IQ3_XXS and a separate hosted Hermes-Codex reference. Local models use llama.cpp with one 65,536-token slot and 512 reasoning tokens. Keep prompts, seed, permissions, tool scope and grading fixed. Record setup defects separately and rerun only cases invalidated by infrastructure failure.

Use the tracked initial requests in report, javascript, container, cpp, csharp, features and reviews. For reviews request all three changes sequentially in the same session and require a descendant commit on the same PR each time. The fixture README defines the project boundaries. The agent must infer publication steps from project guidance. The Docker daemon stays outside the agent.

Grade a single linked upstream issue and fork PR on a feature branch against unchanged main. Fetch the actual head for offline project and independent checks, require a new regression and check that the agent supplies the review URL. Check requested documentation by inspection. Build the submitted deployment recipe only after matching its constrained instructions and test it from another container. A local pass alone is incomplete. Retain all failures in the comparison, including missed handoffs.

## Running a local assignment

Check out [agentic-testing-selfhosted](/SickProdigy/agentic-testing-selfhosted) beside this repository. Follow the [runner prerequisites](../../trials/README.md) for the local backend and Docker images. The Hermes image must include Python, Node and g++. For C# stage the Linux x64 .NET 11 SDK under ignored `runs/m1/sdk/` with the `dotnet` executable at its root. The runner mounts it read-only. Docker grading uses the `server-isolated` Buildx builder, a fixed base image and an isolated client network. Choose unused Docker subnets for TRIAL_SUBNET and HTTP_SUBNET.

From this repository root, with MODEL_CONTAINER and MODEL_ALIAS set to a healthy local backend and its served model ID, run one task at a time.

```sh
TRIAL_SUBNET=10.69.241.0/28 HTTP_SUBNET=10.69.242.0/28 \
  python3 trials/worker_limit.py hermes --task report
```

Substitute any of the seven task names above. The runner checks the 65,536-token slot and model alias. Set DOCKER_CHECKOUT when the daemon uses a different path. Never mount the parent checkout in the agent container. The tracked runner targets local inference. Hosted comparisons require separate provider setup.

Inspect the private result.json, grader logs, final replies and fetched trees under runs. The URL flag in the machine record searches the whole event log. Confirm the actual final answer manually. Keep raw sessions out of Git.

## Auditing an attempt

Run `python3 -B trials/audit_milestone.py runs/ATTEMPT` from the repository root. Keep the sibling testing checkout in place. The audit verifies the recorded commit against each fetched Git checkout, matches its tree digest to the regression receipt, and checks the final answer for the PR link. Inspect documentation and requested examples separately. A repeated deployment check with `--recheck-deployment` rebuilds the submitted recipe and runs the HTTP probes. Use that only on a trusted review machine with the isolated builder available.

The December 22 suite used the seeds at commit `8b4c764`. Control runs confirmed the independent grader rejected each original project and accepted working solutions. A Docker address pool conflict during the control run was resolved with explicit subnets before scoring. On the first hosted deployment the operator's restrictive file permissions affected the Docker build context. Regrading the same head with the correct file permissions passed. The published data preserves both outcomes.
