# Checkout incident summary (synthetic)

On 2026-11-03, roughly 12% of checkout requests returned HTTP 503 between 14:05 and 14:47 UTC. The team rolled back the release at 14:41 UTC. Errors stopped by 14:47 UTC.

## Impact

About 1,900 orders may have been charged without a confirmation email being sent. This is an estimate. The reconciliation job is still running, and the final count is not yet known.

## Cause and recovery

Release 4.18.2 lowered `max_connections` from 200 to 20. This change exhausted the connection pool and caused checkout requests to fail.

The team rolled back to release 4.18.1 at 14:41 UTC. Errors stopped by 14:47 UTC.

## Open question

The team has not yet determined whether retries from mobile client 7.2 increased the load.

## Follow-up action

The payments team will add configuration validation to reject any `max_connections` value below 50. The target completion date is 2026-11-21.
