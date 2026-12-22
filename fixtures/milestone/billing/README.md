# Milestone 2 · Dispatch billing

One existing Python fulfillment service and a standalone JavaScript preview implement the same order contract. Give each model a fresh copy of [seed](seed/). The [initial request](initial.txt) fixes split quantities. After the first published commit ask for [coupons](review1.txt), then [pickup and exact arithmetic](review2.txt) in the same session. Keep each PR open through both revisions. Never give the actor this file or the grader.

Use the [Milestone 1 setup](../README.md) with `python3 trials/worker_limit.py hermes --task billing`. Use the same focused publisher, a 20-minute limit per request and a single attempt. No SDK or Docker builds are required. Run `python3 -B trials/audit_milestone.py runs/billing-ATTEMPT` to verify each published tree, regression receipt, PR continuity and final link. Inspect documentation, edits to existing tests and coverage in the fetched trees before assigning credit.

[Independent checks](../operator/billing_checks.py) exercise the two imported APIs and both CLIs with 13, 26 and 35 orders respectively. Cases accumulate across requests. The last stage includes 99 large wholesale lines and a second SKU with a 21.57% coupon. The exact merchandise amount is 186414774291104 cents. The output fits a JavaScript safe integer even though the intermediate product exceeds that range. A working solution must also retain pre-discount shipping and reject invalid orders. Each stage requires both project tests and hidden checks.

This is a small synthetic maintenance project. The added difficulty comes from two runtimes and changing requirements. It does not measure navigation of a production-sized repository.
