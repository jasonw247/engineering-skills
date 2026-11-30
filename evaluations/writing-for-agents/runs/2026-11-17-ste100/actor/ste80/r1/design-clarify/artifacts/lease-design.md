# Leader leases in the log store (synthetic)

The log store uses a leader lease to limit how long a leader can act as the single writer. A lease gives the leader authority for a limited time. Fencing tokens let storage nodes reject writes from an old leader after they have seen a newer leader's token.

## Lease timing and clock assumption

- The lease lasts 10 seconds.
- The leader renews the lease every 3 seconds.
- The design assumes that clock skew between nodes stays below 500 ms. Clock skew is the difference between the times shown by the nodes' clocks. We have not measured it.

## Fencing writes from an old leader

Every write carries a fencing token. This token is the leader's epoch number. Epoch numbers only increase, so a new leader has a higher token than the previous leader.

Each storage node tracks the highest token it has seen. It rejects any write with a lower token. This check depends on the tokens that the storage node has seen.

Fencing is needed because an old leader can resume after its lease expires:

1. The old leader pauses, for example, during a long garbage collection (GC) pause.
2. It misses its lease renewal, and a new leader is elected.
3. The old leader resumes and tries to write with its old token.
4. A storage node that has seen the new leader's higher token rejects the old leader's write.

Without fencing, storage nodes could accept writes from both leaders. Their writes could cause the log to diverge.

## Serving linearizable reads

A linearizable read must reflect all writes that completed before the read began. The leader can serve these reads only within the lease's safe time window.

The leader stops serving reads 9.5 seconds after its last successful renewal. This cutoff subtracts the 500 ms clock skew bound from the 10-second lease. The safety of this cutoff depends on the clock skew assumption above.

## Retrying an `append`

A timed-out `append` may already have committed. Retrying it can append the same data again. The operation is therefore not idempotent by itself: repeating it can change the result.

Clients must send a request ID with each `append` and reuse that ID when they retry the same request. The leader drops an append if it has already applied that request ID. This prevents the leader from applying that request again.

## Validation gaps

- We have not measured whether clock skew stays below 500 ms.
- We have not tested pauses longer than the 10-second lease.
