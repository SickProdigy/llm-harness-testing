# Repeat the leading-model harness comparison

Run the [worker-limit fixture](../fixtures/worker-limit/) whenever the leading checkpoint changes, after a material harness or tool update, or during a monthly review if something changed. Reserve an idle GPU window. Run one harness at a time. This is an operator-run test.

Start with a healthy llama.cpp container serving one slot on port 11430 at 65,536 tokens. Use the same GGUF, inference image, seed and sampling settings for every harness. The P100 reference uses Q4_0 K/V cache, a 512-token reasoning budget, a 16 GiB host-memory reservation and a 24 GiB limit with swap disabled. Record the actual image IDs, peak host memory, swap and VRAM from model startup through completion. The runner connects to the existing backend and checks its model alias and context.

The operator needs Python 3.9+, Git, Docker access, a free Docker bridge subnet and space for ignored evidence under `runs/`. Make the images available locally before the GPU window. Each arm uses Python 3.12 slim, rootless Gitea 1.27, the Gitea MCP server and a Git-capable OpenCode image (`OPENCODE_IMAGE`, default `local/opencode-harness:2.5.0`). The local OpenCode image extends `ghcr.io/anomalyco/opencode:2.5.0` with `RUN apk add --no-cache git python3`. OpenHands also uses agent-server 1.19.1-python. Hermes uses the image of `HERMES_CONTAINER` (default `hermes`) and the focused files in a sibling [agentic-testing-selfhosted checkout](https://github.com/SickProdigy/agentic-testing-selfhosted/tree/main/hermes-agent). If the Docker daemon sees a different absolute checkout path, set `DOCKER_CHECKOUT` to that path.

From the root of this checkout, substituting the active trial backend name and alias:

```sh
export MODEL_CONTAINER=llama-qwen4-iq2-trial
export MODEL_ALIAS=qwen4-iq2-xxs
python3 trials/worker_limit.py hermes
python3 trials/worker_limit.py opencode
python3 trials/worker_limit.py openhands
```

Each invocation starts a fresh internal network, forge, contributor and actor, with no production Gitea account. It sends the tracked initial request and, if the agent exits successfully with one PR, resumes the conversation with the follow-up. Allow up to 20 minutes per turn plus startup and grading. Hermes uses its focused Gitea publishing tools. OpenCode and OpenHands use their own tools with the same forge and contributor rights. This compares the deployed workflows, including their tool differences.

Use the independent grader's result for each fetched head. A complete pass requires one upstream issue, one linked fork PR against upstream main, passing project and independent checks on both revisions, and a follow-up commit on the original PR. Verify the final replies give the review URL and main stays at the seed. A process exit code alone does not grade the PR. Classify setup failures separately. Publish the verdict, elapsed times, commit IDs and resource measurements in [results](../results.md). Keep the raw run directory private. Repeat a promising challenger on a second fresh task before switching the default.

OpenHands receives the checkout's exact AGENTS.md text through its agent context. Its earlier deployment-order run had the file available on disk but never read it. The ordinary user prompts remain identical across harnesses.

The December 20 comparison used seed `25903043` in all three arms. It included two local Python bytecode files. Subsequent runs copy only Git-tracked fixture sources and seed `0c72d814` on a clean checkout. The four Python source and test files are byte-for-byte identical. Record the seed for every run and use the same revision for all arms.
