# Leader leases in the log store (synthetic)

The leadership paradigm leverages time-bounded exclusivity semantics to facilitate safe single-writer progression. The leader holds a lease of 10 seconds and renews it every 3 seconds. We assume clock skew between nodes stays under 500 ms; we have not measured it.

Every write carries a fencing token, which is the leader's epoch number and only ever increases. Storage nodes reject any write whose token is lower than the highest token they have seen. This matters because a former leader can pause (for example, in a long GC pause), miss its renewal, and then resume after a new leader has been elected. Without fencing, the storage nodes would accept its writes and the two leaders would diverge.

Reads served by the leader are linearizable only while the lease is valid, minus the skew bound: the leader stops serving reads 9.5 seconds after the last successful renewal.

Retrying a timed-out `append` is not idempotent. The append may already have committed, so clients must send a request ID and the leader drops any append whose request ID it has already applied.

Open question: we have not tested pauses longer than 10 seconds.
