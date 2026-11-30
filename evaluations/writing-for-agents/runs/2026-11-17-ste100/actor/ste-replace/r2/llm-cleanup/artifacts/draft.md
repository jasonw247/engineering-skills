# Synthetic service note

The cache stores successful responses for 30 seconds. The cache does not store errors. The benchmark measured a median latency of 70 ms across 20 synthetic requests. Production performance is unknown.

The timeout limits how long the client waits for a response. The timeout does not cancel the remote write. Do not retry a write after a timeout until you know its result.

Keep this command and link target unchanged:

```sh
client --timeout 30 --no-retry
```

[Recovery instructions](https://example.invalid/recovery?mode=no-retry)
