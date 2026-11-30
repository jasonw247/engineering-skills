# Checkout incident summary (synthetic)

On 2026-11-03, approximately 12% of checkout API requests returned HTTP 503 between 14:05 and 14:47 UTC. The incident lasted 42 minutes.

Release 4.18.2 lowered `max_connections` from 200 to 20, causing connection pool exhaustion. The team rolled back to version 4.18.1 at 14:41 UTC, and errors had stopped by 14:47 UTC.

An estimated 1,900 orders may have been charged without a confirmation email being sent. Reconciliation is still running, so the final count is not yet known. Whether retries from mobile client 7.2 amplified the load also remains undetermined.

The payments team will add configuration validation to reject `max_connections` values below 50, with a target completion date of 2026-11-21.
