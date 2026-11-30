# Leader leases in the log store (synthetic)

A leader lease gives one leader permission to act as the log store's writer for a limited time. The leader must renew the lease to keep that permission. The timing parameters are:

- Lease duration: 10 seconds.
- Renewal interval: every 3 seconds. Attempting a renewal does not mean it succeeded.
- Assumed clock skew: less than 500 ms between nodes. Clock skew is the difference between nodes' clock readings. **We have not measured it**, so this bound is an unverified assumption.

Every write carries a *fencing token*: the leader's epoch number, which identifies its leadership generation and increases with each new leader. Each storage node tracks the highest token it has seen and rejects writes with a lower token. This lets storage nodes reject writes from an old leader after they have seen a newer leader's token. Lease timing alone cannot prevent an old leader from sending writes.

For example, a leader can pause during garbage collection, miss a renewal, and resume after a new leader has been elected. It may then send writes using its old epoch. A storage node that has seen the new epoch rejects those writes. Without fencing, the old leader's writes could be accepted and the two leaders could produce conflicting log contents. The rejection rule applies separately at each storage node; electing a new leader does not by itself tell every node about the new epoch.

Leader reads are intended to be *linearizable*: each read appears to take effect at one instant between its invocation and completion, consistent with the order of operations that do not overlap. For lease-based reads, the leader stops serving reads **9.5 seconds after the last successful renewal**: the 10-second lease duration minus the 500 ms clock-skew allowance. A failed renewal does not reset this deadline. The read guarantee depends on the clock-skew assumption holding.

A timed-out `append` has an unknown outcome: it may already have committed even though the client did not receive a response. Retrying it without duplicate detection can append the same data twice. Clients must therefore attach a request ID to each logical append and reuse that ID when retrying. The leader ignores an append if it has already applied that request ID. This duplicate detection is what makes retries safe; `append` is not inherently idempotent (safe to repeat without changing the result).

Unverified assumptions and details to resolve:

- Clock skew has not been measured against the assumed 500 ms bound.
- Pauses longer than the 10-second lease have not been tested.
- This document does not specify how request-ID history survives leader changes or how long it is retained. Those details determine when duplicate detection can protect retries.
