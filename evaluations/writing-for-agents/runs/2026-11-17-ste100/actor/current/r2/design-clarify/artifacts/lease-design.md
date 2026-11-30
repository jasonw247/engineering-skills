# Leader leases in the log store (synthetic)

The log store uses a leader lease to limit how long a leader can act as the single writer. The lease lasts 10 seconds, and the leader renews it every 3 seconds. Fencing tokens protect writes when a former leader resumes after its lease expires.

## Fencing writes from former leaders

Every write carries a fencing token: the leader's epoch number, which identifies a leadership term and only ever increases. Each storage node rejects a write if its token is lower than the highest token that node has seen.

A former leader can pause, for example during garbage collection (GC), miss its lease renewal, and resume after a new leader has been elected. Once a storage node has seen the new leader's higher token, it rejects writes carrying the former leader's lower token. Without fencing, storage nodes would accept the former leader's writes, allowing the two leaders to diverge.

## Serving reads within the lease

A linearizable read reflects the store's state at a single point between the read's start and completion. Reads served by the leader have this guarantee only while its lease is valid, with a margin for clock skew (the difference between nodes' clocks).

The design assumes clock skew stays under 500 ms. The leader therefore stops serving reads 9.5 seconds after its last successful renewal: the 10-second lease minus the 500 ms skew bound.

## Retrying appends

Retrying a timed-out `append` is not idempotent: repeating the operation can append the data again. A timeout does not tell the client whether the append committed.

Clients must include a request ID and reuse it when retrying the same append. The leader drops any append whose request ID it has already applied, preventing the retry from applying that append again.

## Assumptions and validation gaps

- We assume clock skew between nodes stays under 500 ms, but we have not measured it. The read-safety timing above depends on this bound.
- We have not tested pauses longer than 10 seconds. Behavior during those pauses remains an open validation question.
