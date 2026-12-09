**The caller no longer waits for `send`.** A response now confirms only that the message was queued, not that it was sent.

```text
before:  submit: send → return 200          (caller waits for send)

after:   submit: jobs.put → return 202      (caller waits for put only)
         worker: jobs.get → send            (runs separately)
```

## What a 202 now tells the caller

- `jobs.put(message)` returned.
- `send` may have finished, may still be running, or may never run.

Before, a 200 meant `send` had returned. That signal is gone.

## What moved and what's unknown

- **Failures from `send` no longer reach the caller.** They happen in `worker()`, and nothing shown reports them back.
- **Delivery depends on a worker running.** If no worker is consuming `jobs`, messages wait in the queue or are lost.
- **Durability, retry, and ordering are unknown.** No queue implementation was supplied. If `jobs` is in-memory, queued messages are lost on restart. As shown, `worker()` handles one message and does no retry.
- **Callers that relied on 200 meaning "sent" are now wrong.** They need another way to learn the outcome, such as a status lookup or callback. Nothing like that exists in the shown code.

## What the passing tests prove

Each half works alone:

- `submit` returns 202.
- `worker` calls `send`.

Neither test shows that a submitted message actually reaches `send`.
