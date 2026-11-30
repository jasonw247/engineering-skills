# Leader leases in the log store (synthetic)

The log store uses a leader lease to give one leader the right to write for a limited time. The lease lasts 10 seconds, and the leader renews it every 3 seconds. The design assumes that clock skew—the difference between nodes' clocks—stays below 500 ms. We have not measured this skew, so the assumption is unverified.

Every write carries a **fencing token**: the leader's epoch number. Each new leadership epoch has a higher number than the previous one. Each storage node tracks the highest token it has seen and rejects writes with lower tokens.

Fencing protects against a former leader resuming after it has lost its lease. For example, a leader in epoch 7 might pause during garbage collection, miss its renewal, and resume after a new leader takes over in epoch 8. Once a storage node has seen token 8, it rejects writes carrying token 7. Without this check, the former leader could keep writing and cause the log to diverge. The check is local to each storage node: it rejects an older token only after seeing a newer one.

Leader reads are **linearizable** only while the lease is valid, with a margin for clock skew. This means reads and writes behave as if they occur in a single order, with any operation that finishes before another begins appearing first. After each successful renewal:

- The lease lasts 10 seconds.
- The leader stops serving reads after 9.5 seconds (10 seconds minus the assumed 500 ms skew bound).

Retrying a timed-out `append` can append the same data twice: a timeout does not tell the client whether the original append committed. To prevent duplicate appends, clients must include a request ID and reuse that ID when retrying the same operation. The leader drops an append if it has already applied an append with that request ID.

Validation still needed: measure clock skew to check the assumed 500 ms bound, and test leader pauses longer than the 10-second lease. We have not tested such pauses.
