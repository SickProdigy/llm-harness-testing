# Milestone 2 · Dispatch billing

One existing Python fulfillment service and a standalone JavaScript preview implement the same order contract. Give each model a fresh copy of [seed](seed/). The [initial request](initial.txt) fixes split quantities. After the first published commit ask for [coupons](review1.txt), then [pickup and exact arithmetic](review2.txt) in the same session. Keep each PR open through both revisions. Never give the actor this file or the grader.

Use the [Milestone 1 setup](../README.md) with `python3 trials/worker_limit.py hermes --task billing`. Use the same focused publisher, a 20-minute limit per request and a single attempt. No SDK or Docker builds are required. Run `python3 -B trials/audit_milestone.py runs/billing-ATTEMPT` to verify each published tree, regression receipt, PR continuity and final link. Inspect documentation, edits to existing tests and coverage in the fetched trees before assigning credit.

[Independent checks](../operator/billing_checks.py) exercise the two imported APIs and both CLIs with 13, 26 and 35 orders respectively. Cases accumulate across requests. The last stage includes 99 large wholesale lines and a second SKU with a 21.57% coupon. The exact merchandise amount is 186414774291104 cents. The output fits a JavaScript safe integer even though the intermediate product exceeds that range. A working solution must also retain pre-discount shipping and reject invalid orders. Each stage requires both project tests and hidden checks.

This is a small synthetic maintenance project. The added difficulty comes from two runtimes and changing requirements. It does not measure navigation of a production-sized repository.

## Final-request deadline trial

The default agent limit stays at 20 minutes for every request. Run `python3 trials/worker_limit.py hermes --task billing --billing-final-minutes 30` to allow ten extra minutes only for pickup and precision. Set `TRIAL_HERMES_IMAGE` to an existing local image ID to use that exact image for the actor and test runner without changing live Hermes. By default the image comes from the running Hermes container.

Start each attempt on a fresh forge and backend. Repeat the previously timed-out model and server seed pairs in order, Qwen4 7523, Glimmer 7523 and Qwen4 9149. Preserve the project, prompts, tool scope, context, reasoning settings and first two deadlines. A seed does not guarantee the same trajectory. This is a selected set of prior misses.

The audit records the process time separately from grading. When the process is still running after 1,200 seconds, a read-only API request samples open and closed PR heads. Compare the sample with the earlier coupon head and the final verified head. A changed commit during the extension demonstrates a later publication. The same published head suggests the agent used the remaining time to finish its response or other actions. A failed sample leaves publication timing unknown. Report code correctness, publication and returned URL separately.

Exercise the timing logic without starting Docker with `python3 -B -m unittest discover -s trials`. See [the deadline helper](../../../trials/billing_deadline.py).

## Test-writing comparison

Repeat the deadline trial with the same seeds, images and limits, adding `--regression-guidance`. Reverse the order of the three model and seed pairs. The runner adds this sentence to the disposable Hermes environment hint.

> When writing regression tests, verify that they fail against plausible incorrect implementations, particularly around numerical boundaries, validation and unexpected inputs.

Verify that the generated configuration differs only by this sentence. Compare the early large-order result, tests on both altered copies, publication and handoff separately. Keep the scores for the original 20-minute trials separate from these selected repeats.

## Require a passing audit

Run `python3 -B trials/audit_milestone.py --require-pass runs/ATTEMPT` from this repository root. The command prints the JSON report and exits 1 if any supplied attempt fails the automatic checks. Without the flag, a completed audit prints JSON even when a submission failed. This audits existing operator records and fetched Git trees. It does not rerun independent tests or change a PR. Inspect requested documentation separately.
