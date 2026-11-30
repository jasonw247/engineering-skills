# Maintaining `quota_cache.py`

`QuotaCache` retrieves per-tenant quota limits from a backend and keeps them in memory within one cache instance. It does not track usage or enforce quotas. The backend must provide `fetch_limit(tenant_id)`. The module defines a fallback limit of `100`, a nominal TTL of `300` seconds, and its own `Timeout` exception.

## Normal lookup: `limit_for(tenant_id)`

1. Look up the supplied tenant ID in `_entries`. If an entry exists, return its `limit` immediately.
2. On a miss, call `backend.fetch_limit(tenant_id)` with the original ID.
3. If that call raises this module's `Timeout`, return `100` without adding an entry.
4. If the backend returns a value other than `None`, store it under `tenant_id.lower()`, together with `expires_at = clock() + 300`, then return the value.
5. If the backend returns `None`, return `100` without caching it.

Only `None` is treated as a missing limit. Values such as `0` and `False` are cached and returned as supplied; there is no validation of type or range. Repeated lookups that time out or return `None` keep calling the backend because the fallback is not cached.

## Explicit refresh: `refresh(tenant_id)`

`refresh` always calls the backend, even when an entry already exists. It retries this module's `Timeout` indefinitely, sleeping for one second after each timeout. Once a call succeeds, it replaces the entry under `tenant_id.lower()`, records an expiration timestamp, and returns the fetched value.

Unlike `limit_for`, refresh stores and returns `None` if the backend returns it. A later lookup that finds that entry also returns `None`, bypassing the usual fallback of `100`.

## Behavior that can surprise a maintainer

- **Entries never expire.** Although each write records `expires_at`, neither method checks it. A cached entry can be returned indefinitely, regardless of the clock. There is also no eviction or size limit, so entries remain for the lifetime of the instance unless overwritten.
- **Tenant ID normalization is inconsistent.** Writes lowercase the key, but reads use the supplied key unchanged. For example, `limit_for("Acme")` fetches from the backend and writes an entry under `"acme"`. Another `limit_for("Acme")` misses again, while `limit_for("acme")` hits that entry. Different case variants can overwrite the same cached entry even if the backend treats them as distinct tenants. Refreshing a mixed-case ID has the same key mismatch. Tenant IDs should support `.lower()` and be usable as dictionary keys; neither requirement is validated explicitly.
- **Refresh can block forever.** There is no retry limit, deadline, or cancellation mechanism. The cache also supplies no timeout to the backend, so an individual fetch can block as long as the backend allows. Refresh sleeps using real `time.sleep(1)` even if a custom clock was injected.
- **Only the local `Timeout` is caught.** Python's built-in `TimeoutError`, other timeout classes, and other backend exceptions propagate. Exceptions from key handling or the clock also propagate.
- **The lock protects writes, not the whole operation.** Cache reads and backend calls happen outside `_lock`. Concurrent misses can issue duplicate fetches. Competing lookups and refreshes can overwrite each other's results; whichever writes last wins, even if its fetch began earlier and obtained older data. During a refresh, lookups can continue returning the previous cached value. The lock does not make backend access thread-safe.

The optional constructor argument `clock` defaults to `time.monotonic` and is used only when creating expiration timestamps. Advancing a fake clock currently has no effect on cache hits. The default callable is bound when the constructor is defined, so tests that replace `time.monotonic` afterward should pass their fake clock explicitly.

When changing this code, treat expiration, key normalization, refresh retry policy, and handling of `None` as observable behavior changes. Callers may currently rely on indefinite cached values, fallback results, or refresh returning `None`.
