# Checkout incident summary (synthetic)

On 2026-11-03, between 14:05 and 14:47 UTC, about 12% of checkout requests returned HTTP 503.

Release 4.18.2 reduced `max_connections` from 200 to 20. This change caused connection pool exhaustion. The team restored release 4.18.1 at 14:41 UTC. Errors stopped by 14:47 UTC.

About 1,900 orders may have been charged without confirmation emails. This count is an estimate. The final count is unknown because the reconciliation job is not complete. The team does not yet know whether retries from mobile client 7.2 increased the load.

The payments team will add configuration validation to reject `max_connections` values below 50. The target date for completion is 2026-11-21.
