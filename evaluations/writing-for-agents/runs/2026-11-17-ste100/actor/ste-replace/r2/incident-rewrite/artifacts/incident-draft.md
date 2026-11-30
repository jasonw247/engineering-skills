# Checkout incident summary (synthetic)

On 2026-11-03, approximately 12% of checkout requests returned HTTP 503 between 14:05 and 14:47 UTC.

Release 4.18.2 reduced `max_connections` from 200 to 20. This change exhausted the connection pool and caused the HTTP 503 errors. The team restored release 4.18.1 at 14:41 UTC. The errors stopped by 14:47 UTC.

About 1,900 orders may have charges without confirmation emails. This number is an estimate. The reconciliation job continues. The team does not yet know the final count.

The team does not yet know whether retries from mobile client 7.2 increased the load.

The payments team will add configuration validation to reject `max_connections` values below 50. The target completion date is 2026-11-21.
