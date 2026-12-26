# LLM harness testing

[Billing deadline and guidance repeats](results.md#billing-deadline-and-guidance) compare six fresh attempts. Use [the strict audit option](fixtures/milestone/billing/#require-a-passing-audit) to flag a failed workflow in automation.

[Milestone 3](results.md#milestone-3) measures repeatability and whether new tests catch future replay errors. [Run the scanner fixture](fixtures/milestone/warehouse/).

[Milestone 2](results.md#milestone-2) compares three attempts per model on a Python and Node repair with two revisions. [Run the billing trial](fixtures/milestone/billing/).

**Milestone 1** used the [seven-project suite](fixtures/milestone/) across two local models and a hosted Hermes-Codex reference. [See the grading and handoff results](results.md#milestone-1).

We test whether a self-hosted coding agent can take a bug report, fix the code, open a reviewable Gitea PR and update it after feedback. Each published revision is fetched and graded on a disposable forge. The hardware is one 16 GiB Tesla P100.

In the December 20 matched Qwen4 comparison, Hermes finished in **10m 39s**, OpenCode in **14m 22s**, and OpenHands passed the local checks but produced no PR. Start with the [harness results](results.md) and the [repeatable leading-model comparison](trials/README.md). The [model results](/SickProdigy/agentic-testing-selfhosted) cover model selection and memory use.

The subsequent focused Hermes backend trials used the same worker-limit prompts with a clean source-only seed. See [llm-backend-testing](/SickProdigy/llm-backend-testing) under `p100.md` for those timings. The matched harness comparison above uses one shared seed and model configuration across all three harnesses.

## Comparison

1. Check that the harness loads the intended model, can discover the scoped Gitea MCP tools and can run the fixture's project tests.
2. Give each harness the same fresh bug report in its own disposable copy of the same Git commit. Ask for a tested upstream change without specifying tool names. Use separate fixture accounts and the same permissions.
3. Independently check the issue, personal fork, PR target and published commit. Run the original tests and hidden behavior checks on the fetched PR head. Ask for a follow-up and verify it advances the same PR.
4. Record the harness version, GGUF checksum, context, tool profile, time, token use when available, test results, PR and follow-up outcomes, and any operator help. Mark admission and scored runs separately. Never include credentials or raw private sessions in the results.

## Diagnose a failed delivery

Use the [worker-limit fixture](fixtures/worker-limit/) to separate code quality from publication. If local checks pass but the fork or PR is missing, inspect the forge actions and tool permissions first. If the PR exists, grade the fetched head and check that the second request advances that PR. Record a local pass separately from a delivered fix.

For adapter comparisons, use the same harness and tools for stock and trained weights. The [training trials](/SickProdigy/llm-training-testing) show how local-only scoring would have missed a failed handoff.

## Research

- [Syntax #1058](https://syntax.fm/show/1058/can-we-still-be-proud-of-what-we-build/transcript) recommends OpenCode and Pi when you want to swap models and keep the same tools. T3 Code is a frontend for other harnesses.
- [Syntax #1053](https://syntax.fm/show/1053/what-s-in-our-home-lab) covers running coding agents on a home server. [Syntax #976](https://syntax.fm/show/976/pi-the-ai-harness-that-powers-openclaw-w-armin-ronacher-and-mario-zechner) covers Pi's design.

## License

This project's original code and documentation are available under the [MIT License](LICENSE). Third-party models, datasets and tools retain their own licenses.
