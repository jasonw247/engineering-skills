`quota_cache.py` retrieves quota limits for tenants and keeps them in memory. It does not count usage or enforce quotas. Each `QuotaCache` instance has its own cache. The backend must provide `fetch_limit(tenant_id)`.

`limit_for(tenant_id)` first checks the cache with the exact tenant ID from the caller. If an entry exists, the method returns its `limit` without a backend request. Otherwise, it calls `fetch_limit()` with the original tenant ID.

The result of that backend request determines the next action:

- If the backend returns a value other than `None`, the method caches and returns that value.
- If the backend returns `None`, the method returns `DEFAULT_LIMIT`, which is `100`. It does not cache the default.
- If the backend raises this module's `Timeout`, the method returns `100`. It does not cache the default.
- If the backend raises another exception, the exception reaches the caller.

Repeated requests therefore reach the backend again after `None` or `Timeout`, unless another request adds a cache entry. The code does not validate limits. It accepts zero, negative numbers, and other values besides `None`.

`refresh(tenant_id)` always requests a limit from the backend, even if a cache entry exists. After each `Timeout`, it waits one second and tries again. It has no retry limit or deadline. Persistent timeouts can block the caller forever. Other exceptions reach the caller immediately.

After a successful backend call, `refresh()` caches and returns the result, including `None`. A backend result of `None` therefore replaces any previous limit with `None`. A later cache hit in `limit_for()` returns `None`, rather than the default of `100`.

Cache keys need particular care. Both methods write entries under `tenant_id.lower()`, but `limit_for()` reads entries under the original tenant ID. For example, `limit_for("ACME")` stores its result under `"acme"`. Another request for `"ACME"` misses that entry. A request for `"acme"` can return the value fetched for `"ACME"`. If the backend treats these IDs as different tenants, this behavior can return the wrong tenant's limit. Use string tenant IDs because cache writes require `.lower()`.

Cache entries do not expire. Each write sets `expires_at` to the clock value plus `TTL_SECONDS`, which is `300`. Neither method checks `expires_at` or removes old entries. A cache hit can therefore return an old limit indefinitely. The default clock is `time.monotonic`. A supplied clock only affects the stored timestamp. It does not affect the one-second wait in `refresh()`.

The lock protects cache writes only. Cache reads and backend requests occur outside the lock. Concurrent requests for the same tenant can each call the backend. The last cache write wins, even if its request began before another request. The lock does not guarantee that the cache contains the newest backend value.

`Timeout` is a custom exception in this module. The backend must raise this exception, or a subclass, for the default and retry behavior to apply. Python's built-in `TimeoutError` does not trigger that behavior.
