# Maintaining `quota_cache.py`

`QuotaCache` retrieves per-tenant quota limits from a supplied backend and keeps them in memory on each cache instance. It does not count usage or enforce quotas. The backend must provide `fetch_limit(tenant_id)`. The module defines a fallback limit of `100`, a nominal TTL of `300` seconds, and its own `Timeout` exception.

The constructor accepts an optional clock, defaulting to `time.monotonic`. Entries contain a `limit` and an `expires_at` timestamp. A thread lock protects writes to the entries dictionary.

## The two operations

`limit_for(tenant_id)` first looks up the supplied tenant ID exactly as passed. If an entry exists, it immediately returns its stored limit. On a miss, it calls the backend once with the original tenant ID:

- If the backend raises this module's `Timeout`, it returns `100` without caching the fallback.
- If the backend returns `None`, it also returns `100` without caching it.
- Otherwise, it stores the result under `tenant_id.lower()`, records the clock plus `300` as `expires_at`, and returns the result.

`refresh(tenant_id)` always fetches from the backend, even if an entry already exists. It retries this module's `Timeout` indefinitely, sleeping one second between attempts. After any successful backend return, including `None`, it writes an entry under `tenant_id.lower()` with a new timestamp and returns the backend result directly.

## Behavior that can surprise maintainers

**Entries never expire.** Neither method checks `expires_at`, and nothing evicts entries. The TTL is recorded metadata, not an enforced freshness guarantee. Once an entry is reachable by lookup, `limit_for` can serve it indefinitely until a write replaces it. There is no background refresh, public invalidation method, or size bound.

**Read and write keys use different casing rules.** Reads use the original ID; writes lowercase it. For example, `limit_for("Acme")` stores a successful result under `"acme"`, but another call with `"Acme"` misses again. A call with `"acme"` hits that entry. The backend receives the original spelling, so if it treats differently cased IDs as different tenants, their results can overwrite each other under the same lowercase key. Callers need a consistent tenant-ID convention; this implementation does not enforce one.

**`None` means different things in the two methods.** A `None` returned during a `limit_for` miss produces the default and no entry. A `None` returned during `refresh` is cached and returned as `None`. A subsequent lookup using the lowercase key returns that cached `None`, bypassing the default. For example, `refresh("acme")` returning `None` causes `limit_for("acme")` to return `None` too.

**Fallback results are not cached.** Repeated misses that time out or return `None` repeatedly call the backend. A cached value, on the other hand, prevents `limit_for` from contacting the backend at all, regardless of its age.

**Refresh can block forever.** It has no retry limit, deadline, cancellation mechanism, or backoff beyond a fixed one-second sleep. A backend call itself has no timeout imposed by this module. Existing entries remain available while refresh fetches or sleeps, but refresh does not return an existing value when it encounters a timeout. Injecting a clock changes timestamp generation only; retries still use real `time.sleep(1)`.

**Only the locally defined `Timeout` is handled.** Python's built-in `TimeoutError` and unrelated backend exceptions propagate unless they are also instances of this module's `Timeout`. Other failures, including errors while lowercasing IDs or obtaining timestamps, propagate too.

**The lock does not coordinate whole requests.** Cache reads and backend fetches happen outside the write lock. Concurrent misses can issue duplicate backend calls, and a miss can race with a refresh. Whichever write happens last wins, even if its fetch started earlier and its result is older. The lock serializes writes; it does not guarantee freshness or a single fetch per tenant. Separate cache instances and processes do not share entries or locks.

**Inputs and limits are not validated.** Tenant IDs are used as dictionary keys and, on writes, must support `.lower()`; strings are the practical expected input. Every non-`None` backend result is accepted as a limit, including `0`, `False`, negative numbers, or nonnumeric objects. Returned objects are stored and returned directly without copying.

When changing this code, make explicit decisions about expiry enforcement, tenant-ID normalization, handling of `None`, retry policy, and concurrent fetches. Those choices would change observable behavior; the presence of a TTL constant or a lock does not currently provide those guarantees.
