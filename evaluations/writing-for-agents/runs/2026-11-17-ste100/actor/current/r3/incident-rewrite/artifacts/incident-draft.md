# Checkout incident summary (synthetic)

On 2026-11-03, between 14:05 and 14:47 UTC, roughly 12% of checkout requests returned HTTP 503. Release 4.18.2 lowered `max_connections` from 200 to 20, causing connection pool exhaustion.

## Impact and open questions

About 1,900 orders may have been charged without a confirmation email being sent. This is an estimate: the reconciliation job is still running, and the final count is not yet known.

We have not yet determined whether retries from mobile client 7.2 amplified the load.

## Response

The team rolled back to 4.18.1 at 14:41 UTC. Errors had stopped by 14:47 UTC.

## Follow-up

The payments team will add configuration validation that rejects any `max_connections` value below 50. The target completion date is 2026-11-21.
