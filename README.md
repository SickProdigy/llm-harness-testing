# LLM harness testing

Compare Hermes, OpenCode, Pi and OpenHands for coding and Gitea review on a single Tesla P100. The first comparison uses stock Qwen3.6-27B IQ3_S at a 65,536-token context through llama.cpp. Keep deployment configuration in the Docker workspace and training experiments in llm-training.

## Comparison

1. Check that the harness loads the intended model, can discover the scoped Gitea MCP tools and can run the fixture's project tests.
2. Give each harness the same fresh bug report in its own disposable copy of the same Git commit. Ask for a tested upstream change without specifying tool names. Use separate fixture accounts and the same permissions.
3. Independently check the issue, personal fork, PR target and published commit. Run the original tests and hidden behavior checks on the fetched PR head. Ask for a follow-up and verify it advances the same PR.
4. Record the harness version, GGUF checksum, context, tool profile, time, token use when available, test results, PR and follow-up outcomes, and any operator help. Mark admission and scored runs separately. Never include credentials or raw private sessions in the results.

Use [the previous Hermes results](https://github.com/SickProdigy/agentic-testing-selfhosted/blob/main/testing/results.md) for historical context.

## Research

- [Syntax #1058](https://syntax.fm/show/1058/can-we-still-be-proud-of-what-we-build/transcript) recommends OpenCode and Pi when you want to swap models and keep the same tools. T3 Code is a frontend for other harnesses.
- [Syntax #1053](https://syntax.fm/show/1053/what-s-in-our-home-lab) covers running coding agents on a home server. [Syntax #976](https://syntax.fm/show/976/pi-the-ai-harness-that-powers-openclaw-w-armin-ronacher-and-mario-zechner) covers Pi's design.
