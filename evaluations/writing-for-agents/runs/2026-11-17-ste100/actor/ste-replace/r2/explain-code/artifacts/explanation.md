`quota_cache.py` retrieves quota limits for tenants and keeps them in memory. It does not count usage or enforce quotas. Each `QuotaCache` instance has a separate cache and lock.

The constructor accepts a backend and an optional clock. The backend must supply `fetch_limit(tenant_id)`. The default limit is `100`. The default clock is `time.monotonic`.

`limit_for(tenant_id)` follows this sequence:

1. It reads the cache with the exact `tenant_id` from the caller. If an entry exists, it returns the stored limit immediately.
2. If no entry exists, it calls `backend.fetch_limit(tenant_id)` with the exact identifier from the caller.
3. If the backend raises this module's `Timeout`, it returns `100`. It does not cache this default.
4. If the backend returns `None`, it returns `100`. It does not cache this default either.
5. For any other value, it stores the value under `tenant_id.lower()` and returns it. It also stores `expires_at` as the clock value plus `300` seconds.

`refresh(tenant_id)` always calls the backend, even if an entry exists. If the backend raises this module's `Timeout`, the method waits one second and tries again. It continues until a call returns without this exception. It then stores the result under `tenant_id.lower()` and returns the result.

Several details can surprise a maintainer:

- **Entries never expire.** The code writes `expires_at` but never reads it. The `300`-second TTL has no effect on cache reads. An entry can remain in memory indefinitely. The class has no method to remove entries and no limit on cache size.
- **Reads and writes use different tenant keys.** Reads use the caller's identifier. Writes use its lowercase form. After `limit_for("ACME")` stores a result under `"acme"`, another `limit_for("ACME")` still calls the backend. A call to `limit_for("acme")` can return that stored result. If the backend treats these identifiers as different tenants, they can share the wrong limit.
- **`refresh()` can cache `None`.** Unlike `limit_for()`, it stores `None` and returns `None`. A later cache read with the lowercase key also returns `None`, rather than `100`.
- **`refresh()` can block forever.** It has no retry limit and no total time limit. It uses `time.sleep(1)`, so the supplied clock does not control the wait. Existing entries remain available to other callers throughout these attempts.
- **Only the local `Timeout` receives special treatment.** Other exceptions, such as Python's built-in `TimeoutError`, pass to the caller. After a timeout, `limit_for()` returns its default without a cache write. A later cache miss calls the backend again.
- **The lock protects only cache writes.** Cache reads and backend calls occur outside the lock. Concurrent cache misses can cause duplicate backend calls. The last write determines the stored value, even if it comes from an older request. A slow `limit_for()` call can overwrite a result from `refresh()`.
- **The code does not validate limits.** It accepts values such as `0`, negative numbers, and nonnumeric values. `None` has the special behavior described above.

For maintenance, distinguish the apparent intent from the current behavior. The TTL suggests expiry, and lowercase writes suggest case normalization. Neither feature works consistently across the methods. A change to either feature will change results that callers can currently observe.
