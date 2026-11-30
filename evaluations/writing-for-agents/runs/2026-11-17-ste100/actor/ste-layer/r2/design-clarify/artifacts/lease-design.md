# Leader leases in the log store (synthetic)

The log store uses a leader lease to coordinate single-writer access. The lease lasts 10 seconds, and the leader renews it every 3 seconds. The design assumes that clock skew between nodes stays under 500 ms. We have not measured this skew.

## Fencing writes from a former leader

Every write carries a fencing token: the leader's epoch number. Epoch numbers only increase. Each storage node rejects a write if its token is lower than the highest token that node has seen.

A former leader can pause, for example during garbage collection (GC), miss its lease renewal, and resume after a new leader has been elected. Once a storage node has seen the new leader's higher token, it rejects writes carrying the former leader's token. Without fencing, storage nodes would accept the former leader's writes, and the two leaders would diverge.

## When the leader can serve reads

Linearizability means each operation appears to take effect at a single point between its start and completion. Reads served by the leader are linearizable only within the valid lease period, shortened by the clock-skew bound. The leader stops serving reads 9.5 seconds after its last successful lease renewal: the 10-second lease duration minus the assumed 500 ms skew bound.

## Retrying an append

Retrying a timed-out `append` is not idempotent: it can apply the same append more than once because the original append may already have committed. Clients must send a request ID and reuse that ID when retrying the same append. The leader drops any append whose request ID it has already applied.

## Open question

We have not tested pauses longer than 10 seconds.
