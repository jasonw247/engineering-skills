# Synthetic service note

The cache stores successful responses for 30 seconds. It does not store errors.

The benchmark measured a median latency of 70 ms across 20 synthetic requests. Production performance has not been measured.

A timeout ends the wait for a response without canceling the remote write. Do not retry a write after a timeout until you know its outcome.

Keep this command and link target unchanged:

```sh
client --timeout 30 --no-retry
```

[Recovery instructions](https://example.invalid/recovery?mode=no-retry)
