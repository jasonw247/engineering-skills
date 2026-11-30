# Leader leases in the log store (synthetic)

The log store uses a leader lease to support a single writer. A lease gives the leader exclusive authority for a limited time. Fencing tokens let storage nodes reject writes from an older leader after they have seen a newer token.

## Lease timing and reads

- The lease lasts 10 seconds.
- The leader renews the lease every 3 seconds.
- The design assumes clock skew between nodes stays below 500 ms. Clock skew is the difference between the nodes' clock readings. We have not measured it.

Leader reads are linearizable only within the lease's safe read window. A linearizable read reflects a single order of operations that respects their real-time order.

The leader stops serving reads 9.5 seconds after the last successful renewal. This cutoff subtracts the 500 ms clock skew bound from the 10-second lease. The read guarantee depends on the clock skew assumption.

## Fencing writes from an old leader

Every write carries a fencing token. The token is the leader's epoch number: a number that increases with each new leadership epoch. It never decreases.

Each storage node tracks the highest token it has seen. It rejects any write with a lower token.

This check matters when a former leader resumes after a pause:

1. The leader pauses, for example during a long garbage collection (GC) pause.
2. It misses its lease renewal.
3. A new leader is elected with a higher epoch number.
4. The former leader resumes and sends writes with its old token.
5. Storage nodes that have seen the higher token reject those writes.

Without fencing, storage nodes could accept the former leader's writes. The two leaders could then diverge.

## Retrying an `append`

A timeout does not mean an `append` failed. The append may already have committed. Retrying it without duplicate detection can append the same data again, so `append` is not inherently idempotent.

Clients must send a request ID with each append. A client must reuse that ID when it retries the same request. The leader drops an append if it has already applied that request ID.

## Validation gaps

- The clock skew bound of 500 ms is an assumption. We have not measured clock skew between nodes.
- We have not tested pauses longer than 10 seconds. Behavior under those pauses remains untested.
