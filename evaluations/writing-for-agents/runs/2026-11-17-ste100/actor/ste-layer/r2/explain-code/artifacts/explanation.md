`quota_cache.py` retrieves per-tenant quota limits from a backend and keeps them in memory on each `QuotaCache` instance. It supplies limit values; it does not count usage or enforce quotas. The backend must provide `fetch_limit(tenant_id)`. The constructor also accepts a clock, which defaults to `time.monotonic` and is used to calculate stored expiry timestamps.

`limit_for(tenant_id)` first looks for an entry using the tenant ID exactly as supplied. On a hit, it immediately returns the stored `limit`. On a miss, it calls the backend with the original tenant ID. A non-`None` result is stored under `tenant_id.lower()` and returned. A backend result of `None`, or the module's `Timeout` exception, produces `DEFAULT_LIMIT` (`100`) without creating a cache entry. Repeated calls in those fallback cases therefore keep contacting the backend.

`refresh(tenant_id)` always calls the backend, even if an entry exists. It retries the module's `Timeout` exception after sleeping for one second, until a call returns. It then stores the result under `tenant_id.lower()` and returns it. Other exceptions propagate from both methods.

The following details matter when maintaining or calling this code:

- **Entries never expire.** Each write records `expires_at` as the clock value plus `TTL_SECONDS` (`300`), but neither method reads that timestamp. An entry can be returned indefinitely, even after five minutes. The injected clock affects only the recorded timestamp. There is no eviction or invalidation method, so cached tenant entries also accumulate for the lifetime of the instance.

- **Tenant casing changes cache behavior.** Writes lowercase the key, while reads use the supplied key unchanged. For example, a successful lookup for `"Acme"` stores an entry under `"acme"`. Another lookup for `"Acme"` misses and fetches again; a lookup for `"acme"` hits that entry. IDs that differ only in case share a storage key even though the backend receives their original spelling. If the backend treats those IDs as distinct, one tenant's fetched value can overwrite the other's. IDs are expected to support `.lower()` when a write occurs; there is no validation.

- **`refresh()` can make later lookups return `None`.** A backend return of `None` counts as a successful refresh and is cached. Refresh itself returns `None`, and a subsequent lookup that hits that entry also returns `None`. The fallback to `100` applies to a backend `None` result on a `limit_for()` miss, not to a cached `None`. Because expiry is unused, that cached value remains until overwritten.

- **A refresh can block indefinitely.** There is no retry limit, deadline, cancellation mechanism, or increasing delay. Only the locally defined `Timeout` exception, including its subclasses, triggers retries; Python's built-in `TimeoutError` and unrelated backend timeout exceptions propagate. The sleep uses `time.sleep(1)` directly, so injecting a clock does not control retry delays. Existing cached values remain available while a refresh retries. The module also sets no deadline on an individual backend call.

- **The lock protects writes only.** Cache reads and backend fetches happen outside the lock. Multiple callers can miss together and issue duplicate fetches. A lookup and a refresh, or two refreshes, can race: the last write wins, even if its result is older. A caller can continue to read the previous value while another thread fetches a replacement. The lock does not make the full lookup or refresh operation atomic.

- **Backend values are not validated.** The code distinguishes `None` explicitly, so values such as `0` and `False` are stored and returned rather than replaced with `100`. It also accepts negative values and other types. Callers must not assume that every return is a positive integer.

When changing this module, check the intended rules for tenant identity, expiry, missing limits, and refresh retries with its callers. Those decisions affect observable behavior: enforcing the recorded TTL would add backend calls, normalizing reads would change which entries hit, and rejecting `None` during refresh would change both its return value and later lookup results.
