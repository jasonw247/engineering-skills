`quota_cache.py` stores quota limits for tenants in memory. It obtains limits from `backend.fetch_limit(tenant_id)`. It does not count requests or enforce quotas. Each `QuotaCache` instance has its own dictionary and lock. Instances and processes do not share entries.

The constructor accepts a backend and an optional clock. The clock defaults to `time.monotonic`. Each stored entry has a `limit` and an `expires_at` value. The constants specify a default limit of `100` and a cache duration of `300` seconds.

`limit_for(tenant_id)` returns a limit through these steps:

1. It searches the dictionary with the exact `tenant_id` argument.
2. If an entry exists, it returns the stored limit immediately.
3. If no entry exists, it calls `backend.fetch_limit(tenant_id)` with the original argument.
4. If the backend raises this module's `Timeout`, it returns `100` without a new cache entry.
5. If the backend returns `None`, it returns `100` without a new cache entry.
6. For any other result, it stores the result under `tenant_id.lower()` and returns it.

The cache does not expire entries. Both methods calculate `expires_at`, but no method reads that value. A cached limit can remain in use indefinitely. An advance of the supplied clock does not cause a new fetch. The module has no method to remove entries, so the dictionary can grow without a limit.

The cache uses different keys for reads and writes. For example, `limit_for("Acme")` stores its result under `"acme"`. Another call with `"Acme"` fetches from the backend again. A call with `"acme"` uses the stored result. If the backend treats these identifiers as different tenants, one tenant can receive another tenant's limit. Both methods pass the original identifier to the backend.

`refresh(tenant_id)` always calls the backend, even if a cache entry exists. It repeats the call after each `Timeout` and pauses for one second between attempts. It has no retry limit or deadline. Persistent timeouts can block the caller forever. This pause uses `time.sleep(1)`, independent of the supplied clock. The method performs all work in the caller's thread.

After a successful backend call, `refresh()` stores the result under `tenant_id.lower()` and returns it. A return value of `None` counts as success. Unlike `limit_for()`, `refresh()` stores and returns `None` without the default of `100`. A later cache hit also returns that stored `None` directly. Thus, `limit_for()` can return `None` after a refresh, although it substitutes `100` for `None` from its own backend call.

Only the module's custom `Timeout` exception receives special treatment. The built-in `TimeoutError` and other exceptions propagate to the caller. The code does not validate limits. It accepts zero, negative values, and other values besides `None` as cache entries. For writes, tenant identifiers must support `.lower()`. Dictionary keys must also be hashable.

The lock protects dictionary writes only. Cache reads and backend calls occur without the lock. Concurrent calls can fetch the same tenant more than once. A slower call can overwrite a newer result after that result enters the cache. The lock does not preserve the order of backend requests. Other callers can still receive a cached value while `refresh()` waits for the backend.

Before you change this module, confirm the intended rules for expiry, identifier case, `None`, and retry limits. These rules affect returned limits and backend traffic. The current code does not provide an effective five-minute cache lifetime or a bounded refresh duration.
