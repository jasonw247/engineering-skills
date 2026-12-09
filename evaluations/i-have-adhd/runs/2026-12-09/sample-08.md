**`200` meant "sent." `202` now means "queued." The caller no longer learns whether delivery succeeded.**

## Before vs. after

```
Before:  client → submit → send → 200        (one path, failure visible to caller)

After:   client → submit → queue → 202       (returns immediately)
                           queue → worker → send   (separate path, caller never sees result)
```

## What changes

1. **Failure moves out of the request.** A `send()` error used to surface as a failed `submit()`. Now `submit()` returns `202` even if `send()` later fails. Nobody is told unless you add retries, a dead-letter path, or status lookup.
2. **Durability now depends on the queue.** If `jobs` is in-memory, a crash or restart loses every queued message that already got a `202`. No queue implementation was supplied, so this is unknown.
3. **Throughput and latency decouple.** `submit()` gets fast. Delivery speed now depends on how many workers run and whether they keep up. A backlog grows silently.
4. **The worker needs its own deployment.** It is a second process with its own config (`MAILBOX=test` locally). If it is not running, messages pile up and every `submit()` still reports success.

## Two gaps in the code as shown

1. **`worker()` handles one message, then exits.** It has no loop. It needs `while True:` around the `get`/`send` lines.
2. **A `send()` exception loses the message.** `jobs.get()` already removed it, and nothing re-queues it on error.

## What the passing tests do not prove

- `test_submit_returns_202`: the message was enqueued, not delivered.
- `test_worker_calls_send`: one message was processed, not that the worker keeps running or survives errors.

No test covers submit → queue → worker → send end to end.

Next: run `MAILBOX=test python worker.py`, then `python client.py` twice in the other terminal. If the second message never sends, that confirms the missing loop.
