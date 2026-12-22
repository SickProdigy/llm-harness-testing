# Milestone 3 · Scanner replay

The [request](initial.txt) directs the agent to an existing [protocol](seed/PROTOCOL.md). One request per fresh copy. Agents have to find the Python and Node paths, work out replay semantics, preserve unrelated behavior, test and deliver a linked fork PR. This 11-file synthetic project is about twice the source size of the billing fixture. It is still a small service.

## Repeat the trial

Follow the [runner prerequisites](../README.md) and run `python3 trials/worker_limit.py hermes --task warehouse` from the harness repo. Run twice per model with fresh agent, forge and backend state. Local order is Glimmer, Qwen4, Qwen4, Glimmer. Use llama.cpp seeds 4271 for each first run and 7523 for each second run. The hosted reference uses provider defaults. Keep the 65,536-token local context, 512 reasoning budget, 60 turns and 20-minute agent deadline. Report both total request times and their arithmetic mean, including grading and excluding setup. Count failures separately and keep them in the timing data.

Audit with `python3 -B trials/audit_milestone.py runs/warehouse-ATTEMPT`. Grade published commits, including both APIs and CLIs with 22 [independent cases](../operator/warehouse_checks.py), reporting and allocation checks. Inspect the new tests and preservation of original checks. Keep the operator directory and all other submissions unavailable to the actor.

## Test sensitivity

Score this separately from solution correctness. On fresh copies of a passing submission, use `python3 trials/warehouse_mutations.py SOURCE NEW_DEST RUNTIME FAULT`. Cross python and node with three errors.

- retry counts duplicate deliveries again.
- precision admits a later event when floating point collapses two distinct sequence numbers.
- conflict drops future rows before validating a conflicting batch.

Use the offline isolated grader in `trials/milestone.py` on each copy. Confirm the independent suite rejects the error. Count a detection only when the submitted suite fails on the injected behavior. Check failure messages and exclude setup errors. The original seed tests should pass on a correct implementation and miss all six faults. Avoid running agent code on the host. Do not include raw sessions or real credentials in public reports.
