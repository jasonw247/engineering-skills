# Synthetic service note

The cache stores successful responses for 30 seconds. It does not store errors. The benchmark measured a median latency of 70 ms across 20 synthetic requests. Production performance has not been measured.

A timeout stops the client from waiting for a response. It does not cancel the remote write. Before you retry a write after a timeout, confirm the outcome of the first attempt.

Keep this command and link target unchanged:

```sh
client --timeout 30 --no-retry
```

[Recovery instructions](https://example.invalid/recovery?mode=no-retry)
