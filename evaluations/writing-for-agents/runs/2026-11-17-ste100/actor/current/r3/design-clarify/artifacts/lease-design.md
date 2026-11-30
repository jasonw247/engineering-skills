# Leader leases in the log store (synthetic)

A leader lease gives one leader the right to write to the log store for a limited time. The lease lasts 10 seconds, and the leader renews it every 3 seconds.

## Fencing writes from former leaders

Every write carries a fencing token: the leader's epoch number. Epoch numbers only increase. Each storage node rejects any write whose token is lower than the highest token that node has seen.

A former leader can pause, for example during garbage collection (GC), miss its lease renewal, and resume after a new leader has been elected. Once a storage node has seen the new leader's higher token, it rejects writes carrying the former leader's lower token. Without fencing, storage nodes would accept the former leader's writes, and the two leaders would diverge.

## Serving reads within the lease

A linearizable read behaves as if it took effect at a single instant between its start and completion. Reads served by the leader are linearizable only within the lease's validity period, shortened by the clock-skew bound.

We assume clock skew between nodes stays under 500 ms; we have not measured it. To allow for that bound, the leader stops serving reads 9.5 seconds after the last successful renewal: the 10-second lease minus 500 ms.

## Retrying appends

Retrying a timed-out `append` is not idempotent: it can append the same data twice. A timeout does not tell the client whether the original append committed. Clients must include a request ID and reuse it when retrying the same append. The leader drops any append whose request ID it has already applied.

## Validation gap

We have not tested pauses longer than 10 seconds.
