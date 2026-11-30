# Maintaining `quota_cache.py`

`QuotaCache` gets a quota limit from a backend and keeps it in memory. Each cache instance has its own entries. The module does not enforce quotas or track quota use. It only returns limits.

The backend must provide `fetch_limit(tenant_id)`. The code expects tenant IDs to support `.lower()` when it stores an entry. `DEFAULT_LIMIT` is `100`. `TTL_SECONDS` is `300`.

## Normal lookup: `limit_for(tenant_id)`

1. Look for an entry under the exact `tenant_id` passed by the caller.
2. If an entry exists, return its stored `limit` at once.
3. Otherwise, call `backend.fetch_limit(tenant_id)` with the original ID.
4. If the backend raises this module's `Timeout`, return `100`. Do not store an entry.
5. If the backend returns `None`, return `100`. Do not store an entry.
6. For any other result, store it under `tenant_id.lower()` and return it.

The code does not validate the result's type or range. For example, it stores and returns `0`, negative numbers, and `False`. Only `None` causes the missing-value fallback.

## Forced update: `refresh(tenant_id)`

`refresh` always calls the backend, even when an entry exists. On this module's `Timeout`, it sleeps for one second and tries again. It repeats until a call returns without that exception. It then stores the result under `tenant_id.lower()` and returns the result.

There is no retry limit, total deadline, or cancellation option. A backend that keeps raising `Timeout` can block the caller forever. The backend call itself has no timeout imposed by this module. The retry delay uses `time.sleep(1)`, even if the caller supplies a custom clock.

## Behavior that can surprise a maintainer

### Entries never expire

Both methods set `expires_at` to `clock() + 300` when they store an entry. The default clock is `time.monotonic`. However, no code reads `expires_at` or removes expired entries. A lookup can return a cached value indefinitely. The TTL is stored metadata, not an enforced freshness rule.

There is also no size limit, eviction policy, or public removal method. Stored entries remain for the lifetime of the instance unless another write replaces them.

### Lookup and storage use different keys

Lookups use the supplied ID unchanged. Writes use its lowercase form. Backend calls also use the supplied ID unchanged.

For example, `limit_for("ACME")` can fetch a value and store it under `"acme"`. A later `limit_for("ACME")` misses again and calls the backend. A later `limit_for("acme")` returns the stored value.

IDs that differ only in case share the same stored key. If the backend treats those IDs as different tenants, one tenant's result can be returned for another. `refresh("ACME")` also writes under `"acme"`; it does not make an uppercase lookup hit.

### `None` has different meanings in the two methods

`limit_for` treats a backend result of `None` as missing data. It returns `100` without caching it.

`refresh` treats any normal backend return as success, including `None`. It stores and returns `None`. A later lookup that hits that entry returns `None` directly, without using `DEFAULT_LIMIT`. Since expiry is not checked, that value can persist indefinitely. A refresh can also replace a valid limit with `None`.

### The lock protects writes only

Both methods hold `_lock` while they update `_entries`. Cache reads and backend calls run outside the lock. Concurrent misses can therefore make duplicate backend calls for the same tenant.

There is no check of request order or data age before a write. A slow lookup can overwrite a value from a completed refresh. The last write wins. During a refresh, other callers can continue to read the old cached value.

### Error handling is narrow

The handlers catch the `Timeout` class defined in this file, including its subclasses. Python's built-in `TimeoutError` and unrelated backend timeout classes are not caught. Other backend errors propagate to the caller. Errors from `.lower()` or the supplied clock also propagate.

Fallback values from `limit_for` are not cached. Repeated calls after missing data or timeouts will keep calling the backend. `refresh` never returns the default as an error fallback.

## Maintenance checks

When changing this code, check expiry behavior, mixed-case IDs, and `refresh` returning `None`. Check concurrent writes if freshness matters. Changes in these areas can change what callers receive, so confirm the intended behavior before relying on the TTL or the lock.
