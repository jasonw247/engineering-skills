# Maintaining `quota_cache.py`

`QuotaCache` gets a quota limit for a tenant from a backend. It keeps results in memory on each cache instance. It does not count usage or enforce quotas. It has no disk storage or shared cache across instances or processes.

The backend must provide `fetch_limit(tenant_id)`. The module defines `DEFAULT_LIMIT = 100`, `TTL_SECONDS = 300`, and its own `Timeout` exception.

## Normal lookup: `limit_for(tenant_id)`

1. Look for the exact `tenant_id` key in `_entries`. If an entry exists, return its `limit` immediately.
2. On a cache miss, call `backend.fetch_limit(tenant_id)` with the original ID.
3. If that call raises this module's `Timeout`, return `100`. Do not store a fallback entry.
4. If the backend returns `None`, also return `100` without storing an entry.
5. Otherwise, store the result under `tenant_id.lower()` and return it. Store `expires_at` as the current clock value plus 300 seconds.

Only `None` means that a limit is missing. Values such as `0` and `False` are stored and returned. The code does not check the type or range of a limit.

## Forced update: `refresh(tenant_id)`

`refresh()` always calls the backend, even when an entry exists. It uses the original ID for the backend call. On this module's `Timeout`, it sleeps for one second and tries again. It has no retry limit, deadline, or cancellation check. A persistent timeout can block the caller forever. The backend call itself also has no timeout imposed by this code.

Once a call returns without that exception, `refresh()` stores the result under `tenant_id.lower()`. It sets a new `expires_at` and returns the result. It stores and returns `None` too. An existing entry stays in place while retries continue.

## Behavior that can surprise a maintainer

### Entries never expire

Neither method reads `expires_at`. The five-minute TTL is metadata only. A matching cache hit can return the same value forever, even after the backend changes. There is no public removal method or size limit. Entries can accumulate for the life of the instance.

### Reads and writes use different keys

Reads use the ID exactly as supplied. Writes use its lowercase form. For example, `limit_for("Acme")` fetches from the backend and stores the result under `"acme"`. Another call with `"Acme"` misses again. A call with `"acme"` can use that stored result.

IDs that differ only by case share a storage key. If the backend treats those IDs as different tenants, one tenant's result can overwrite another tenant's cached limit. Do not assume that the backend normalizes IDs: this module passes the original ID to it.

IDs need to be hashable for lookup and support `.lower()` for storage. The code does not validate them. Invalid IDs can fail at different points in the two methods.

### `None` depends on how it entered the cache

A backend `None` during `limit_for()` produces the default and leaves the cache unchanged. A backend `None` during `refresh()` becomes a stored value. A later lookup with a matching key returns that stored `None`, without applying the default.

Timeout and missing-value fallbacks from `limit_for()` are not cached. Repeated misses therefore keep calling the backend.

### Exception handling is narrow

The retry and fallback rules catch only this module's `Timeout` and its subclasses. Built-in `TimeoutError` and unrelated backend exceptions propagate to the caller. Exceptions from ID handling or the clock also propagate.

### The lock covers writes only

The lock protects entry updates. It does not cover cache reads or backend calls. Several callers can miss at once and fetch the same tenant in parallel. A lookup can return an old value while a refresh is in progress. The last write wins, even if its backend request started earlier and returned older data.

## Time and maintenance checks

The constructor accepts a clock callable. Its default is `time.monotonic`. The clock supplies expiry timestamps only; it does not control retry delays. `refresh()` calls `time.sleep(1)` directly.

When changing this module, check expiry behavior, mixed-case IDs, concurrent updates, backend results of `None` and `0`, and `Timeout` exceptions. Adding expiry checks will change what callers see. Making `refresh()` use the default for a `None` result will also change its behavior.
