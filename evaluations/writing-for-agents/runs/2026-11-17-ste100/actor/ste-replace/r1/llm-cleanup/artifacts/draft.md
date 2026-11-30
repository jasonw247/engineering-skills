# Synthetic service note

The cache stores successful responses for 30 seconds. The cache does not store errors.

The benchmark measured a median latency of 70 ms across 20 synthetic requests. No measurements are available for production performance.

A timeout ends the wait for a response. The timeout does not cancel the remote write.

After a timeout, confirm the result of the write before you retry it.

Keep this command and link target unchanged:

```sh
client --timeout 30 --no-retry
```

[Recovery instructions](https://example.invalid/recovery?mode=no-retry)
