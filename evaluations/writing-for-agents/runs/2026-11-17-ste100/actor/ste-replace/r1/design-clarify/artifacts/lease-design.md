# Leader leases in the log store (synthetic)

## Lease duration and clock skew

A lease gives the leader the sole right to write for a limited time. The lease lasts 10 seconds. The leader renews it every 3 seconds.

Clock skew is the difference between the clocks on different nodes. We assume that clock skew stays below 500 ms. We have not measured it.

## Write protection with fencing tokens

Every write carries a fencing token: the leader's epoch number. Epoch numbers only increase. Each storage node rejects a write if its token is lower than the highest token that node has seen.

A former leader can pause, for example, because of garbage collection (GC). It can miss its lease renewal and resume after the system elects a new leader. Without fencing tokens, storage nodes would accept writes from the former leader. The two leaders could then write different data.

## Read safety

A linearizable read returns the latest data at some instant between the request and the response. Reads from the leader are linearizable only while its lease is valid, with a margin for the assumed clock skew. The leader stops reads for clients 9.5 seconds after the last successful renewal. This cutoff is the 10-second lease duration minus the 500 ms skew bound.

## Append retries

A retry of an `append` after a timeout is not idempotent: it can append the same data again. The append may have committed before the timeout.

Clients must send a request ID with each append and use the same ID for each retry of that append. The leader ignores an append if it has already applied that request ID.

## Open question: long pauses

We have not tested pauses longer than 10 seconds.
