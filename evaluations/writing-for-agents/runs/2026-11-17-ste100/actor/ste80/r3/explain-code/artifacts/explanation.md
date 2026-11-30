# Maintaining `quota_cache.py`

`QuotaCache` gets a quota limit for a tenant from a backend. It stores results in memory on each cache instance. It does not track quota use or enforce a limit. It does not share entries with other instances or processes.

The backend must provide `fetch_limit(tenant_id)`. The code expects tenant IDs that support `.lower()`, normally strings. `DEFAULT_LIMIT` is `100`. `TTL_SECONDS` is `300`.

## How the methods work

### `limit_for(tenant_id)`

1. Look up the exact `tenant_id` in `_entries`. If an entry exists, return its `limit` at once.
2. On a cache miss, call `backend.fetch_limit(tenant_id)` with the original ID.
3. If the backend raises this module's `Timeout`, return `100`. Do not cache this fallback.
4. If the backend returns `None`, return `100`. Do not cache this fallback either.
5. For any other result, store it under `tenant_id.lower()`. Set `expires_at` to `clock() + 300`, then return the result.

The method accepts values such as `0` and `False`. Only `None` causes the fallback. The code does not check the result's type or range.

### `refresh(tenant_id)`

`refresh` always calls the backend, even when an entry exists. After each `Timeout`, it sleeps for one second and tries again. After a successful call, it stores the result under `tenant_id.lower()`. It also sets `expires_at` to `clock() + 300`. It then returns the result.

Unlike `limit_for`, `refresh` stores and returns `None` if the backend returns `None`.

## Behavior that can surprise a maintainer

### Entries never expire

Both methods write `expires_at`, but neither method reads it. A cache hit can therefore return an old limit indefinitely. The five-minute TTL has no effect on reads. There is no public method to remove an entry or clear the cache.

The constructor accepts a `clock`, which defaults to `time.monotonic`. This clock only sets the stored timestamp. It does not control retry delays. `refresh` uses `time.sleep(1)` directly.

### Reads and writes use different keys

Reads use the supplied ID as-is. Writes use its lowercase form. Backend calls also use the supplied ID as-is.

For example, `limit_for("Acme")` stores a result under `"acme"`. A second call with `"Acme"` misses again and calls the backend. A call with `"acme"` hits the stored entry.

If the backend treats `"Acme"` and `"acme"` as different tenants, their cached results can mix. A call for `"Acme"` can overwrite the entry later read by `"acme"`.

### `refresh` can make cached reads return `None`

If `refresh("acme")` gets `None`, it caches `None` as the entry's limit. Later, `limit_for("acme")` finds that entry and returns `None`, without applying the default. This differs from a cache miss where the backend returns `None`: that path returns `100` and stores nothing.

### Error handling differs between the methods

`Timeout` is a custom exception defined in this file. The handlers do not catch Python's built-in `TimeoutError` or unrelated timeout exceptions. Other exceptions propagate to the caller.

`limit_for` makes one backend attempt per cache miss. A timeout returns the default immediately. Repeated misses can therefore make repeated backend calls.

`refresh` has no retry limit or overall deadline. It can block forever if the backend keeps raising `Timeout`. The cache also sets no timeout on an individual backend call. A backend call that never returns can block either method.

### The lock only protects writes

Both methods acquire `_lock` when they store an entry. Reads and backend calls run outside the lock. The lock does not prevent concurrent requests for the same tenant from calling the backend at the same time.

Concurrent fetches can finish in a different order from the order in which they started. The last write wins. An older result can overwrite a newer result, including one from `refresh`. The backend must tolerate concurrent calls if callers share a cache across threads.

## Checks to keep in mind when changing the code

Changes to expiry checks or tenant ID handling will change current behavior. Changes should also account for the two methods' different handling of `None` and `Timeout`. For concurrent use, check both duplicate backend calls and the order of cache writes.
