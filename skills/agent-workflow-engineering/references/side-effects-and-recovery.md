# Side effects and recovery

## Closing the remote-effect crash gap

External mutations typically follow `persist intent → call provider → persist receipt`. A worker can crash between any two steps, and local intent persistence alone does not create a distributed transaction with the remote API.

Before any call that could create the effect, whether a first submit or a same-key retry, check the current approval, payload digest, cancellation state, and deadline. A same-key retry of an attempt that never reached the provider creates the effect for the first time, and the provider's deduplication window does not stop it. When dispatch is no longer authorized, only look up the outstanding attempt.

A local check does not bound when the request arrives: a worker can pass it, pause, and send after the approval expires. Only the provider can close that gap, by enforcing an expiry sent with the request. Where the provider accepts no deadline, state that the cutoff holds at the local check and is not guaranteed at the provider.

| State observed on recovery | Safe recovery action |
| --- | --- |
| Intent persisted, dispatch provably never started | Submit with the stored logical operation ID and approved payload. |
| Provider lookup confirms prior completion | Record the receipt locally and advance without calling the mutation again. |
| Provider guarantees that the original attempt and a same-key, same-payload retry create at most one effect, even if their processing overlaps or either arrives first | Retry with the identical idempotency key and payload. Without that guarantee, as when a retention window can lapse before the provider checks the key or concurrent requests can both pass the key check and commit, reconcile instead. |
| Provider confirms the earlier attempt did not execute and can no longer commit (rejected, expired, or cancelled on its side) | Submit. |
| Lookup returns no record while the earlier request may still be in flight | Treat as uncertain; an absent record is not non-execution. |
| Outcome unknown (timeout, network drop, ambiguous 5xx) | Move to an explicit `uncertain` / reconciliation state; never blindly re-run non-idempotent effects. |
| Provider deduplication window expired before recovery | Treat missing provider lookup records as inconclusive; escalate or reconcile via domain records before resubmitting. |

### Key scoping and concurrency

For each retry route, bound the time from the start of provider retention to the last possible key check. Add consecutive delays, including dead-letter storage, replay, worker pauses and transit. Take the longest path across alternatives. Unless retention covers it, restrict retries to proven safe paths and reconcile uncertain outcomes.

- Build idempotency keys from `(workflow_id, logical_action_id)`, not from a payload hash or a step ID: a payload-hash key merges two legitimate identical actions, and a loop can visit one step for two distinct authorized actions. Store a payload digest with the key to catch a retry whose payload changed.
- A lease or version check protects only local transitions. A worker can pause after its last ownership check and dispatch after its successor already has; the version check then rejects the stale receipt write, but both calls reached the provider. Overlapping dispatches are safe only when the provider deduplicates the logical action within its retention window, including a request that arrives while another is still in flight, or enforces an equivalent one-time transition. A fencing token does not: it rejects the older token only after the newer one arrives, so both commit when the older call lands first. Without that provider guarantee, treat an action the previous owner may have dispatched as uncertain during takeover.
- Where a third-party API offers neither idempotency keys nor deterministic lookup, state the resulting `at-least-once` or manual-reconciliation boundary explicitly rather than claiming `exactly-once` semantics.

## Retries and fallible compensations

- Retry transient transport/rate-limit errors at the failing step boundary with both attempt and deadline caps. Replaying the whole workflow because step 3 failed re-executes the unguarded side effects of steps 1 and 2. Avoid nested retry loops across SDK, activity, and workflow layers that multiply load.
- Model each compensation (refund, revoke, cancel) as a first-class action with its own operation ID, preconditions, retry policy, and failure escalation: a compensation can fail, and it cannot undo a physical shipment or a sent message. Reconcile an uncertain forward action before compensating it.

## Bound approvals and cooperative cancellation

- Bind human approvals to `(approver, action_id, payload_digest, workflow_version, expires_at)`. Deduplicate repeated approval clicks, and invalidate or re-prompt when the underlying payload or state changes before execution.
- Separate `cancellation_requested`, `aborted_before_dispatch`, `completed_before_cancel`, and `compensation_required`: cancelling a local task or HTTP request never guarantees the remote server aborted an in-flight mutation.

## Fault-injection checks

Verify recovery with deterministic fakes or fault injection at each crash point the workload has: crash after intent write, crash after remote commit before receipt write, duplicate signal delivery, approval expiry inside an active deduplication window, recovery after the deduplication window, a stale worker resuming after takeover, and cancellation while the outcome is unknown.

Have the fake record committed effects per logical action separately from submission attempts. Two submissions under one key are correctly one shipment, and a broken fake can create two shipments behind one receipt; call counts and final workflow state cannot tell these apart. Assert one committed effect after a lost-receipt retry. On a lookup-only path, assert that the count of mutation attempts did not change: a forbidden same-key submit can return the original receipt and create no new effect. Assert an unchanged effect count only in a scenario that rules out a pending commit, since an earlier request still in flight can commit after a correct lookup-only recovery. Final assistant text never shows that an effect ran once.
