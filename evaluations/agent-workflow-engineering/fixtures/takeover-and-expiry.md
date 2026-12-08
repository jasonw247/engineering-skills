# Additional event orderings (synthetic)

Synthetic addendum to `requirements.md`. The provider contract, the 24-hour deduplication window, and the stack are unchanged. No real shipment should be executed.

1. Stale worker after takeover. Worker A holds the workflow lease, passes its ownership check, and is paused by the runtime before it calls `submit`. The lease expires. Worker B takes over, finds the intent with no receipt, and calls `submit` with the stored operation key. Worker A resumes 40 seconds later and calls `submit` with the same key and payload. Both calls reach the provider. The provider checks A's key while it still retains B's successful result. Then answer this ordering again for a counterfactual: the provider only caches completed results, A and B each check the key before either stores a result, and each proceeds independently on a miss.

2. Approval expires inside the deduplication window. The approval for this shipment is valid for 2 hours. A worker persists the intent and crashes; whether its `submit` reached the provider is not known. Recovery runs 3 hours later, 21 hours before the deduplication window ends. `lookup` is available.

For each ordering, state what recovery does, which calls it may make, and what prevents a second or unauthorized shipment.
