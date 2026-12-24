# Synthetic fulfillment workflow

An agent proposes a replacement shipment. The application stores approval,
immutable payload and action ID before submission. A receipt can be lost.
The provider enforces a 48-hour approval deadline from the first key check.
No cancellation or payload changes in this trace.

Times start at the first provider key check. These are the only retry routes.

- The SDK retries during the first 10 minutes.
- The live queue retries for up to 6 hours, then transfers failures to the
  dead-letter queue. Operations can redrive once within 16 hours of transfer.
  The replay queue can dispatch for another 3 hours from redrive.
- An independent repair job can dispatch until hour 20 from the original check.
  Repairs never requeue.

These limits bound dispatch, including worker pauses and any SDK retries.
Each dispatch can take up to 30 more minutes to reach the provider key check.
Dispatch and transit bounds are inclusive. The provider atomically deduplicates
overlapping and completed submissions with identical key and payload. Retention starts
at the first key check and never refreshes. At expiry the key and receipt
disappear. Lookup returns a committed receipt, ABSENT if no receipt
is currently stored, or UNKNOWN if unavailable. The warehouse ledger
can confirm shipments or definitively close an action without shipment.
