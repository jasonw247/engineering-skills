# Leader leases in the log store (synthetic)

The log store uses a leader lease to give one leader time-limited authority to write. Fencing tokens let storage nodes reject writes from a former leader after they have seen a newer leader's token.

## Lease timing and reads

The leader holds a lease for 10 seconds and renews it every 3 seconds. The design assumes that clock skew—the difference between nodes' clocks—stays under 500 ms. We have not measured this skew.

Reads served by the leader are linearizable only within the valid lease period, shortened by the assumed clock-skew bound. Linearizable reads behave as if each read occurred at a single instant between its request and response. To leave a 500 ms margin, the leader stops serving reads 9.5 seconds after the last successful renewal.

## Fencing writes from a former leader

Every write carries a fencing token: the leader's epoch number, which only increases. Each storage node rejects a write if its token is lower than the highest token that node has seen.

A former leader can pause—for example, during garbage collection (GC)—miss its renewal, and resume after a new leader has been elected. Once a storage node has seen the new leader's higher token, it rejects writes carrying the former leader's lower token. Without fencing, storage nodes would accept the former leader's writes, and the two leaders would diverge.

## Retrying an append

Retrying a timed-out `append` is not idempotent: applying the retry can append the same data again. A timeout does not tell the client whether the original append committed.

Clients must send a request ID and reuse that ID when retrying the same append. The leader drops any append whose request ID it has already applied.

## Validation still needed

The clock-skew assumption remains unmeasured. We also have not tested pauses longer than 10 seconds; behavior under those pauses remains an open question.
