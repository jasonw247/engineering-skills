# Synthetic service note

The cache stores successful responses for 30 seconds. Errors are not cached. In a benchmark of 20 synthetic requests, median latency was 70 ms. Production performance has not been measured.

The timeout stops waiting for a response without canceling the remote write. Wait until you know the write's outcome before retrying.

Keep this command and link target unchanged:

```sh
client --timeout 30 --no-retry
```

[Recovery instructions](https://example.invalid/recovery?mode=no-retry)
