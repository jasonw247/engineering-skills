# Leader leases in the log store (synthetic)

The log store uses a leader lease to limit how long a leader can act as the single writer. The lease lasts 10 seconds. The leader renews it every 3 seconds.

Every write carries a fencing token: the leader's epoch number. Each new leadership term has a higher epoch number. Each storage node tracks the highest token it has seen. It rejects writes with a lower token.

A former leader can pause long enough to miss a renewal. For example, a long garbage collection (GC) pause can stop it from running. It can then resume after a new leader has been elected. Once a storage node has seen the new leader's higher token, it rejects writes from the former leader. Without fencing, the storage nodes could accept writes from both leaders, causing their logs to diverge.

Leader reads are linearizable only within the safe lease window. Linearizable reads reflect a single order of operations that respects their real-time order. To account for clock skew, the leader stops serving reads 9.5 seconds after the last successful renewal: the 10-second lease minus a 500 ms allowance. This rule assumes that clock skew between nodes stays below 500 ms. We have not measured clock skew, so this assumption is unverified.

A timed-out `append` may already have committed. Retrying it is not idempotent: the retry can append the same data again. Clients must send a request ID and reuse that ID when they retry the same append. The leader drops any append whose request ID it has already applied.

Testing gap: we have not tested pauses longer than 10 seconds.
