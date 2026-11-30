# Leader leases in the log store (synthetic)

## Lease timing

A lease gives the leader the right to act as the single writer for a limited time. The lease lasts **10 seconds**, and the leader attempts to renew it every **3 seconds**. A renewal attempt alone does not extend the lease; the renewal must succeed.

The design assumes that clocks on different nodes differ by less than **500 ms**. This clock-skew bound has **not been measured**, so the safety claims that depend on it remain conditional on that assumption.

## Fencing stale leaders

Every write carries a **fencing token**: the leader's epoch number. Epoch numbers increase with successive leaders. Each storage node tracks the highest token it has seen and rejects writes with a lower token.

For example, a leader in epoch 7 might pause during garbage collection, miss its lease renewal, and resume after a leader in epoch 8 has been elected. Once a storage node has seen token 8, it rejects writes carrying token 7. This prevents the former leader from continuing to write to that node.

The rejection rule is local to each storage node: it takes effect when that node sees the newer token. This document does not yet specify how a new leader establishes fencing across the storage nodes it needs to use.

## Serving reads

Leader reads are **linearizable**—they behave as if each read took effect at a single instant between its request and response—only while the lease is valid, with a margin for clock skew.

The leader stops serving reads **9.5 seconds after the last successful renewal**: the 10-second lease duration minus the 500 ms skew margin. Attempting a renewal does not reset this deadline; a successful renewal does.

## Retrying appends

A timed-out `append` may already have committed; the timeout only tells the client that it did not receive a successful response. Retrying without duplicate detection can therefore append the same data twice.

Clients must attach a request ID to each logical append and reuse that ID for retries of the same append. The leader ignores an append whose request ID it has already applied. This duplicate detection is what makes retries safe; `append` is not inherently idempotent.

## Open questions and validation gaps

- The assumed clock-skew bound of less than 500 ms has not been measured.
- Pauses longer than the 10-second lease have not been tested.
- The timing reference for a successful renewal, including how renewal latency affects the read deadline, is not specified here.
- The procedure for establishing fencing across storage nodes is not specified here.
- The lifetime of request-ID records and whether they survive leader changes or restarts are not specified here. Retry safety depends on the leader retaining the relevant record.
