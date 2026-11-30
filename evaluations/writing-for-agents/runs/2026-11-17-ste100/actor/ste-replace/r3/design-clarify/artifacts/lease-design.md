# Leader leases in the log store (synthetic)

The log store uses a leader lease to give one leader the right to write for a limited time.

## Lease duration and clock skew

The leader holds a lease for 10 seconds and renews it every 3 seconds.

The design assumes that clock skew between nodes stays below 500 ms. Clock skew is the difference between the times that node clocks report. We do not have measurements to confirm this assumption.

## Write protection with fencing tokens

Every write carries a fencing token. The token is the leader's epoch number. Epoch numbers only increase. Each storage node records the highest token it receives. It rejects any write with a lower token.

A former leader can pause during garbage collection and miss a lease renewal. When it resumes, another node can already be the leader. Without fencing tokens, storage nodes could accept writes from both leaders. The two leaders could then produce different log histories.

The rejection rule depends on the tokens that each storage node receives. After a node sees a higher token, it rejects writes with the former leader's lower token.

## Limit for reads from the leader

A linearizable read acts as if it occurs at one point between its request and response. The leader can serve linearizable reads only while its lease is valid, with a margin for clock skew.

The leader stops reads 9.5 seconds after the last successful lease renewal. This limit subtracts the assumed 500 ms of clock skew from the 10-second lease.

## Retries after an append timeout

A timeout does not mean that an `append` failed. The leader can commit the append before the client receives the timeout. A retry is not idempotent by itself: it can apply the same append again.

Clients must send a request ID with each append. Clients must use the same ID for a retry. If the leader already applied an append with that request ID, it discards the duplicate append.

## Open checks

- We do not have measurements to confirm the assumed clock skew bound of less than 500 ms.
- No tests cover pauses longer than 10 seconds.
