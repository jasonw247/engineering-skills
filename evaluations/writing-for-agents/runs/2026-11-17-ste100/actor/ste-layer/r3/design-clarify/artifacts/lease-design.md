# Leader leases in the log store (synthetic)

The log store uses a leader lease to limit how long a leader can act as the single writer. The lease lasts 10 seconds, and the leader renews it every 3 seconds. We assume that clock skew (the difference between nodes' clocks) stays under 500 ms. We have not measured this skew.

## Fencing writes from a former leader

Every write carries a fencing token: the leader's epoch number, which only increases. Each storage node tracks the highest token it has seen and rejects writes with a lower token.

A former leader can pause for garbage collection (GC), miss its lease renewal, and resume after a new leader has been elected. Once a storage node has seen the new leader's higher token, it rejects writes carrying the former leader's lower token. Without fencing, storage nodes would accept the former leader's writes, and the two leaders would diverge.

## Serving reads within the lease

Reads served by the leader are linearizable: they behave as if each read took effect at a single point between its request and response. This guarantee holds only within the valid lease period, shortened by the clock-skew bound. The leader therefore stops serving reads 9.5 seconds after the last successful renewal (10 seconds minus 500 ms).

## Retrying appends

A timed-out `append` may already have committed. Retrying it is not idempotent: the retry can append the same data again. Clients must send a request ID and reuse it when retrying the same append. The leader drops any append whose request ID it has already applied.

## Untested behavior

We have not tested pauses longer than 10 seconds. Behavior after these pauses remains an open question.
