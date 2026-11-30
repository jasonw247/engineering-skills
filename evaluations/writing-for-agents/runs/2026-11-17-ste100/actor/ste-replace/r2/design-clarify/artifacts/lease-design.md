# Leader leases in the log store (synthetic)

## Lease duration and clock skew

A lease gives the leader the right to act as the only writer for a limited time. The leader holds a lease of 10 seconds and renews it every 3 seconds.

The design assumes that clock skew between nodes stays below 500 ms. Clock skew is the difference between the times on node clocks. We have not measured this difference.

## Fencing tokens for writes

Every write carries a fencing token. This token is the leader's epoch number. The epoch number identifies the leader's term and only increases. Each storage node rejects a write if its token is lower than the highest token that node has seen.

Fencing protects against writes from a former leader. For example:

1. A leader pauses for garbage collection and misses its lease renewal.
2. The system elects a new leader with a higher epoch number.
3. The former leader resumes and sends writes with its old token.
4. Storage nodes that have seen the higher token reject these writes.

Without fencing, storage nodes could accept writes from both leaders. The two leaders could then have different data.

## Lease limit for reads

A linearizable read returns data consistent with a single order of reads and writes. That order respects the actual order of operations that do not overlap.

Reads from the leader are linearizable only within the valid lease period, less the assumed clock skew bound. The leader serves reads only until 9.5 seconds after the last successful lease renewal. This limit is the 10-second lease duration minus the 500 ms bound.

## Request IDs for append retries

An `append` is not idempotent: a repeat request can apply the same append more than once. A timeout does not prove that the append failed. The append may already have committed.

Clients must send a request ID with each append. If an append times out, the client must use the same request ID for the retry. The leader ignores an append if it has already applied an append with that request ID.

## Open validation question

We have not tested pauses longer than 10 seconds.
