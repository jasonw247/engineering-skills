# Maintaining `quota_cache.py`

`QuotaCache` retrieves per-tenant quota limits from a supplied backend and keeps them in memory. It stores configuration values; it does not count usage or enforce quotas. Each instance has its own dictionary, backend reference, clock, and thread lock. Nothing is persisted or shared automatically between instances or processes.

The backend must provide `fetch_limit(tenant_id)`. The module defines its own `Timeout` exception, a fallback limit of `100`, and a nominal cache TTL of `300` seconds. The optional clock defaults to `time.monotonic`.

## Normal lookup: `limit_for(tenant_id)`

1. Look up the exact supplied key in the dictionary. If an entry exists, return its stored `limit` immediately.
2. On a miss, call `backend.fetch_limit(tenant_id)` with the original tenant ID.
3. If that call raises this module's `Timeout`, return `100` without caching the fallback.
4. If the backend returns a value other than `None`, cache it under `tenant_id.lower()`, along with `expires_at = clock() + 300`, and return the value.
5. If the backend returns `None`, return `100` without creating an entry.

The check is explicitly against `None`, so values such as `0` and `False` are cached and returned as supplied. There is no validation of the limit's type, sign, or range.

## Explicit update: `refresh(tenant_id)`

`refresh` always calls the backend, even if a cached entry exists. It retries this module's `Timeout` indefinitely, sleeping for one real second between failures. Once a call returns normally, it replaces the lowercased cache entry, records a new expiration timestamp, and returns the fetched value.

This is a synchronous, blocking operation. It has no retry limit, overall deadline, or cancellation mechanism. A backend that keeps raising `Timeout` can keep the caller waiting forever; a backend call that hangs also blocks the caller. The injected clock affects timestamps only, not the real `time.sleep(1)` retry delay.

## Behavior that may surprise a maintainer

- **Entries never expire.** Both write paths record `expires_at`, but lookups never check it. `TTL_SECONDS` does not currently control freshness. An exact-key cache hit can return an old value indefinitely, and there is no eviction or public invalidation method. The dictionary can keep growing as new tenants are cached.
- **Key normalization is asymmetric.** Writes lowercase the tenant ID; lookups do not. For example, `limit_for("Acme")` fetches and stores under `"acme"`. Another lookup of `"Acme"` still misses, while `limit_for("acme")` hits. Backend calls also receive the original spelling. If the backend treats differently cased IDs as distinct tenants, their results can overwrite the same lowercased entry and a lowercase lookup can return the other tenant's value. Use string tenant IDs: a successful write calls `.lower()` and the lookup requires a hashable key.
- **`None` means different things in the two methods.** A normal lookup treats a backend `None` as missing and returns `100` without caching. A refresh treats it as a successful result, caches `None`, and returns `None`. Subsequent exact-key hits also return `None`, bypassing the default. Thus `refresh` can replace a valid cached limit with `None`.
- **Failure handling is narrow.** Only the locally defined `Timeout` is caught around the backend call. Built-in `TimeoutError`, unrelated timeout exception classes, and other backend exceptions propagate. In `refresh`, such exceptions stop the retry loop. Errors from key normalization or the clock also propagate.
- **Fallbacks are not cached.** Repeated misses that time out or return `None` keep calling the backend. A normal exact-key hit avoids the backend entirely, even if that backend is now unavailable.
- **The lock covers writes only.** Dictionary reads and backend calls happen outside the lock. Concurrent misses can trigger duplicate fetches, and lookups can keep returning the old value while a refresh runs. Competing fetches or refreshes overwrite each other in write order; an older response can overwrite a newer one if it completes later. The lock does not make the entire fetch-and-store operation atomic.

When changing this module, make explicit decisions about expiration, tenant ID casing, the meaning of `None`, and retry policy. The current implementation exposes all of these behaviors to callers despite its small size.
