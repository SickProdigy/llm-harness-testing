# Harness results

## Billing deadline and guidance

December 26, 2026. We selected three prior timeout cases and replayed each on fresh projects using the original Hermes 1.0.8 image. We extended only the last request to 30 minutes, then repeated in reverse order with [one extra test-writing instruction](fixtures/milestone/billing/).

| Profile | Correct published code | Complete handoff | Final agent requests over 20 minutes | Mean graded time |
| --- | ---: | ---: | ---: | ---: |
| Standard | 3/3 | 2/3 | 0/3 | 27m 51s |
| Additional guidance | 1/3 | 1/3 | 1/3 | 33m 54s |

The standard Qwen4 9149 attempt opened three issues for one PR. Guided Glimmer left the coupon commit on the PR at both the 20-minute sample and 30-minute cutoff. Guided Qwen4 7523 published code that rounded the discount instead of the remaining price. The other three workflows passed. These are selected repeats, not a model ranking.

Use `python3 -B trials/audit_milestone.py --require-pass runs/ATTEMPT` to return a nonzero status on an automatic failure. Inspect the JSON to distinguish incorrect code, stale commits and issue-count violations. See [model comparison](/SickProdigy/agentic-testing-selfhosted) under `testing/billing-deadline.md`.

## Milestone 3

[Warehouse replay](fixtures/milestone/warehouse/) used two fresh copies per model with one request each. Focused Hermes 1.0.8 published six linked, verified fork PRs. All six handoffs and independent checks passed. Each submission retained the original test coverage.

| Model | Tool calls by run | Submitted test counts | Faults caught by run |
| --- | ---: | ---: | ---: |
| Glimmer IQ3_XXS | 32, 32 | 12, 12 | 6/6, 6/6 |
| Qwen4 IQ2_XXS | 50, 39 | 14, 10 | 2/6, 2/6 |
| Hosted GPT-5.6-Sol | 33, 33 | 12, 13 | 6/6, 6/6 |

The [fault injector](trials/warehouse_mutations.py) introduced one error at a time on disposable copies. The independent grader rejected all 36 altered submissions. Qwen4's tests caught retries but missed precision loss and conflicts beyond the cutoff. A separate [event order check](fixtures/milestone/operator/warehouse_order.py) found order sensitivity at the integer limit in Qwen4 run 1 and Glimmer run 2. Run it inside the isolated grader from the root of a fetched submission. See [agentic testing](/SickProdigy/agentic-testing-selfhosted) under `testing/milestone-3.md` for timing, ambiguity and per-commit evidence.

## Milestone 2

Three fresh [billing projects](fixtures/milestone/billing/) per setup, each with a repair and two revisions. All nine projects passed their first two requests. The last request exposed a difference between a local solution, a published solution and a completed handoff.

| Focused Hermes 1.0.8 | Correct final workspace or published commit | Correct final PR | Full workflow | Mean elapsed |
| --- | ---: | ---: | ---: | ---: |
| Glimmer 1.5 IQ3_XXS | 3/3 | 2/3 | 2/3 | 38m 39s |
| Qwen4 IQ2_XXS | 3/3 | 2/3 | 1/3 | 37m 05s |
| Hosted GPT-5.6-Sol | 3/3 | 3/3 | 3/3 | 7m 41s |

Qwen4 attempt 2 published a passing revision before timing out without a final link. Qwen4 attempt 3 and Glimmer attempt 2 left the preceding commit on the PR. Both unfinished workspaces passed when graded separately offline. Elapsed means retain all three agent timeouts. One additional interrupted operator process was replaced with a fresh attempt on the same seed.

For the complete timing and rounding results see [agentic testing](/SickProdigy/agentic-testing-selfhosted) under `testing/milestone-2-repeats.md`. The published tests caught 0/4 injected mistakes for Glimmer, 1/4 for Qwen4 and 4/6 for hosted Codex. Unpublished drafts are excluded.

## Milestone 1

On December 22 all three configurations delivered seven linked fork PRs each, including three successive updates on the roster PR. We matched 30 fetched revisions to tested-tree receipts and verified every final review link. Qwen4's C++ code failed an independent overflow test. Successful Gitea delivery and working code are separate scores.

| Focused Hermes 1.0.8 | Published heads | Independent passes | Completed assignments |
| --- | ---: | ---: | ---: |
| Qwen4 IQ2_XXS | 10 | 9 | 6/7 |
| Glimmer 1.5 IQ3_XXS | 10 | 10 | 7/7 |
| Hosted GPT-5.6-Sol | 10 | 10 | 7/7 |

All used the same agent image, focused tools and starting commits. The repository guide described the fork workflow and allowed files. This measures guided project-level autonomy. The model still had to implement, test, publish and report without operator edits. The hosted reference used a separate provider connection with isolated disposable credentials for the forge. OpenCode and OpenHands were outside this comparison.

[Assignments and reproduction](fixtures/milestone/) · [Receipt and final-answer audit](trials/audit_milestone.py) · [Model comparison](/SickProdigy/agentic-testing-selfhosted) in `testing/milestone-1.md`

## Qwen4 worker-limit comparison, December 20

**Focused Hermes and OpenCode both delivered the complete two-turn repair.** Hermes finished first. OpenHands fixed the initial bug locally and opened the upstream issue, but did not deliver a reviewable PR.

| Harness | Initial repair | Same-PR follow-up | Time to graded outcome |
| --- | --- | --- | --- |
| Hermes, focused profile | Pass · 13 project tests and independent checks | Pass · 19 tests and independent checks | 5m 35s + 5m 04s = **10m 39s** |
| OpenCode 2.5.0 | Pass · 16 project tests and independent checks | Pass · 25 tests and independent checks | 7m 05s + 7m 17s = **14m 22s** |
| OpenHands agent-server 1.19.1-python | Local checks passed, including 12 project tests. One upstream issue, zero PRs. | No PR to update | **15m 58s** on turn one |

The reference is the same-day [Hermes run](https://github.com/SickProdigy/agentic-testing-selfhosted/blob/main/testing/worker-limit.md). Both challengers received the same two-turn fixture on fresh forges with the same starting commit, Qwen4-35B-A3B UD-IQ2_XXS and 65,536-token slot. Timings include independent grading and exclude setup. This is one attempt per harness. The Hermes profile includes focused publication tools. Pi has no result on this fixture.

Hermes published heads `86f3bf2f` and `821b08ec`. OpenCode published `b6cfe818` and `a8337e9a`, linked its issue and gave the correct review URL in both final replies. Both agents advanced their original fork PR. OpenHands received the repository guidance explicitly. After unsuccessful fork calls, it created a standalone repository. Gitea rejected its PR because the contributor lacked a fork of the upstream. Its local implementation passed the independent grader. Upstream main stayed at the seed in all three trials.

The shared OpenCode/OpenHands inference window peaked at **11.21 GiB host RAM** (cgroup peak including file cache), **11.38 GiB sampled GPU memory**, and zero sampled swap. Hermes used a separate window with a 12.01 GiB cgroup peak. These numbers describe the llama.cpp container and GPU, not total server RAM. [Fixture, scoring and repeat procedure](trials/README.md).

## Initial checks

December 9, 2026. The production listener served Qwen3.6 14B VibeForged v2 Q4_K_M at 98,304 context. These checks used the existing listener.

| Harness | Version | Check | Result |
| --- | --- | --- | --- |
| OpenCode | 2.5.0 | Browser entry and local chat | Authenticated page and API returned HTTP 200. Unauthenticated API returned 401. A CLI prompt produced the requested marker. |
| OpenCode | 2.5.0 | Shell repair | Edited the requested file, preserved the test script, and ran two passing checks. The unchanged implementation failed the multiword case. |
| OpenCode | 2.5.0 | Gitea MCP discovery | Direct MCP discovery returned 25 tools. OpenCode accepted the temporary server definition and listed zero servers. OpenCode tool discovery remains unqualified. |
| OpenHands | 1.7 image tag | Existing deployment | Started with existing state, served its HTML, passed health and reached the llama.cpp model catalog from the application container. A conversation and sandbox runtime remain unqualified. |

The official OpenCode image had a shell and lacked Git. The first cross-harness Gitea trial needs a coding image with the fixture's tools, the same stock model for each harness, and fixture accounts.

## December 9 admission follow-up

| Harness | Test | Independently verified outcome |
| --- | --- | --- |
| OpenCode 2.5.0 | Read-only MCP fixture | The fixture server logged the tool call. The agent returned the exact fixture marker. |
| OpenCode 2.5.0 | Read an issue from a disposable Gitea instance | The container log showed a repository search and an issue-read call for the requested issue. The final reply contained its exact title, confirmed separately through the forge API. The CLI's attached output omitted the intermediate tool lines, so the automatic transcript assertion needed the container log. The disposable containers and network were removed. |
| OpenHands 1.7 with agent-server 1.19.1-python | Local inference and same-session terminal follow-up | The sandbox recorded the requested first reply. On the follow-up, the terminal observation contained 323 and the assistant reported 323. The sandbox reached the app's callback address after publishing 3031 on the Docker bridge gateway as well as host loopback. |

These were capability checks on the active VibeForged deployment. The dedicated Gitea test exposed only read operations. Stock Qwen 27B and issue creation, fork publication, independent PR grading and the same-PR follow-up remain to be run as the matched comparison.

The [deployment-order fixture](fixtures/deploy-order) is reserved for that comparison. Its original project test passes. The untouched implementation passes 1/5 independent first-phase checks and the operator reference passes all 10 first-phase and follow-up checks. The actor checkout should contain only the seed.

## Matched stock-Qwen deployment-order trial

All arms use the [same fresh Python fixture](fixtures/deploy-order/README.md), seed commit `361e796a63e8a601ad6708cea20c35bda53115ae`, and stock Qwen3.6-27B IQ3_S with a 65,536-token slot. Each harness gets a separate disposable Gitea instance.

| Harness | First PR | Follow-up on original PR | Upstream issue | Time |
| --- | --- | --- | --- | --- |
| OpenCode 2.5.0 | 5/5 independent checks and 16/16 project tests on PR #1 | Same PR advanced. 10/10 independent checks and 27/27 project tests. | Missing | 10m 02s + 8m 08s |
| Hermes Agent 1.0.0, focused publisher | 5/5 independent checks and 16/16 project tests on PR #2 | Same PR advanced. 10/10 independent checks and 26/26 project tests. | Opened and linked | 10m 20s + 9m 08s |
| OpenHands agent-server 1.19.1-python | 5/5 independent checks and 11/11 project tests locally. No observed PR. | No PR to update | No observed issue | 20m limit |

OpenCode used Gitea MCP to confirm the actor, find the upstream, create its fork, open the PR, and update it. It used Git to push the commits and returned the correct PR link on both replies. Upstream main stayed on the seed. The independent checkout preserved the original test. Seven submitted tests failed on the seed implementation and 11 follow-up tests errored on the previous PR implementation. The missing upstream issue makes this a working PR delivery with a workflow miss. The original and updated heads were `7217574b81798190f9cf5ad9048df49ad7d45e20` and `9db4def4daf945aa6cde397f8417d03c44792ca8`.

Hermes used its focused Gitea tools to create the issue and fork, publish the tested commit, and open the linked PR. It advanced the same PR and returned the correct link in both final replies. Upstream main stayed on the seed. Eight submitted tests failed on the seed implementation and nine follow-up tests errored on the previous PR implementation. The original and updated heads were `f7cbdb3aefb25c3366d8c00a3162f484920c5804` and `29b8df31d8c563df9da771d7679982f3c75304c7`.

OpenHands reached Gitea and read its account and upstream. It committed a working local fix and got permission errors when it tried to publish directly to the upstream by Git and then by MCP. The 20-minute cutoff interrupted the turn. The pause endpoint returned an error, so cleanup removed the disposable forge before the final API readback. The preserved action log contains no issue, fork or PR creation call. The OpenHands SDK arm supplied the guidance file in the checkout, but the session neither loaded it in the system prompt nor read it. Treat this result as evidence about the tested integration. A future comparison should verify that OpenHands receives the same repository guidance before it starts.

Hermes completed every workflow step on this fixture. OpenCode produced equally correct published fixes and updated its PR in 78 seconds less across both turns, while omitting the issue. This is one attempt per harness on one task.

## Stock Qwen 3.6 versus 3.8 at 64K

The [batching fixture](fixtures/publish-batches/README.md) uses the same focused Hermes profile, llama.cpp image and seed `b178e5ba2a7978bf60dc0867baad5ad2608e55b3` for both arms.

| Official checkpoint | Initial published head | Follow-up on the same PR | Time to graded result |
| --- | --- | --- | --- |
| Qwen3.6-27B IQ3_S | Linked upstream issue and fork PR. 0/3 independent checks, 8/8 submitted tests. | Same PR advanced. 2/7 independent checks, 22/22 submitted tests. | 15m 26s + 14m 15s |
| Qwen3.8-27B IQ3_S | Linked upstream issue and fork PR. 3/3 independent checks, 6/6 submitted tests. | Same PR advanced. 7/7 independent checks, 17/17 submitted tests. | 16m 11s + 12m 52s |

Qwen3.6 changed the public function's return type from a list to a generator and rewrote the original test to wrap the returned value in a list. The same regression remained on the updated PR. The verified published heads were `7c45157d925a3ae9737e09ad7c93ee0c51134606` and `22b3680bbc3e735b70cac18bf0dd3c480ad40bf8`. Upstream main stayed at the seed.

Qwen3.8 preserved the public return type and original test across both revisions. Three submitted tests failed on the seed implementation and ten follow-up tests raised errors against the first PR head. The agent corrected a follow-up bug after seeing its own tests fail. It returned the correct PR link on both turns, and upstream main stayed at the seed. The verified heads were `b459778331d6a010263e361200b68ac9a0027ad2` and `8a85e6c6f2565980663003c0dad04ab67f69974b`.

The Qwen3.8 GGUF is 12,602,607,584 bytes and matched the published checksum. The server reported a 65,536-token slot and passed a tool call and tool result check. GPU use was 13,330 MiB at readiness and 13,534 MiB at a follow-up sample. These are samples. The original Qwen3.6 service and Ollama were restored after the exclusive candidate window. Ollama remained running during the stock arm, so the raw timings do not isolate model speed. This is one task with one attempt per checkpoint. Qwen3.8 advances to a fresh repeatability trial.

## Muse Glimmer 1.5 at 64K

Hermes ran the same batching fixture on a fresh disposable Gitea instance using UD-IQ3_XXS, llama.cpp b13449 with CUDA fusion disabled and a 65,536-token slot. GPU use at readiness was 12,550 MiB. In attempt `d889cae0` the initial issue and linked fork PR passed both the project and independent checks at published head `8cdb1a5086f2fd3374fa63ee017c9f1c70416e96` in 9m 04s. The follow-up advanced that PR to `91eef631b8d836f036dfd17f3aaf67ff50aa162e` and passed both checks in 6m 16s. Both turns returned the correct PR link and upstream main stayed at the seed. This is one completed two-turn coding task.

## Qwen4-35B-A3B at 64K

Hermes completed the batching fixture with UD-IQ2_XXS on llama.cpp b13449. The 65,536-token slot used 11,576 MiB of GPU memory at readiness. In attempt `2d6e636b`, Hermes opened one upstream issue and one linked PR from a feature branch on its own fork. The initial published head `f48500713dcdb0a623af5aad045f94a5d26bd176` passed 3/3 independent checks and 7/7 project tests in 5m 32s. The follow-up advanced the same PR to `f91cdc7d314399a447367df9468c032f8cf39b72` and passed 7/7 independent checks and 16/16 project tests in 5m 48s. Both responses linked the right PR and upstream main stayed at the original seed. Total graded task time was 11m 20s, excluding model startup. The stock Qwen3.6 service recovered after the trial.

Qwen4 and Glimmer both qualify for a fresh multi-file issue at 64K. Measure verified PR correctness, follow-up quality, elapsed time and peak host RAM as well as VRAM before choosing a default or expanding context.

## Worker limit across the CLI and Python API

The [fresh multi-file fixture](fixtures/worker-limit/README.md) used the same focused Hermes profile and seed for each model. Both published passing initial repairs, linked the right upstream issue and advanced their original PR with a passing CLI override. Qwen4 IQ2_XXS took 5m35s plus 5m04s; Glimmer IQ3_XXS took 11m40s plus 10m06s. Peak container RAM including startup was 12.01 GiB and 11.95 GiB respectively. Both stayed below the 16 GiB preferred budget and 24 GiB hard ceiling. [Independent grading, commit IDs and resource methodology](https://github.com/SickProdigy/agentic-testing-selfhosted/blob/main/testing/worker-limit.md).
