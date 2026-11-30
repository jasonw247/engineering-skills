# Leader leases in the log store (synthetic)

The log store uses a lease to give one leader the right to write for a limited time. The lease lasts 10 seconds, and the leader renews it every 3 seconds. The design assumes clock skew between nodes stays under 500 ms. We have not measured whether that assumption holds.

## Fencing writes from a former leader

Every write carries a fencing token: the leader's epoch number. Epoch numbers only increase. Each storage node rejects any write whose token is lower than the highest token that node has seen.

A former leader can pause, for example during garbage collection (GC), miss its lease renewal, and resume after a new leader has been elected. Fencing lets a storage node reject the former leader's writes once that node has seen the newer epoch. Without fencing, storage nodes would accept the former leader's writes, and the two leaders would diverge.

## When the leader can serve reads

Reads served by the leader are linearizable only within the lease period shortened by the clock-skew bound. The leader therefore stops serving reads 9.5 seconds after the last successful renewal: the 10-second lease minus the 500 ms skew bound. This rule depends on the unmeasured clock-skew assumption above.

## Retrying appends

Retrying a timed-out `append` can append the same data twice: the original append may already have committed. To prevent this, clients must send a request ID and reuse it when retrying the same append. The leader drops any append whose request ID it has already applied.

## Untested pause behavior

We have not tested pauses longer than 10 seconds. Behavior during these pauses remains an open question.
