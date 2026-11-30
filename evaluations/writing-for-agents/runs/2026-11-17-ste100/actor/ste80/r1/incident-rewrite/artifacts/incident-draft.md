# Checkout incident summary (synthetic)

On 2026-11-03, roughly 12% of checkout requests returned HTTP 503 between 14:05 and 14:47 UTC. Release 4.18.2 reduced `max_connections` from 200 to 20, which caused connection pool exhaustion.

## Customer impact

About 1,900 orders may have been charged without a confirmation email being sent. This count is an estimate. The reconciliation job is still running, and the final count is not yet known.

## Response and recovery

The team rolled back to release 4.18.1 at 14:41 UTC. The errors stopped by 14:47 UTC.

## Open question

The team has not yet determined whether retries from mobile client 7.2 increased the load.

## Follow-up action

The payments team will add configuration validation to reject `max_connections` values below 50. The target completion date is 2026-11-21.
