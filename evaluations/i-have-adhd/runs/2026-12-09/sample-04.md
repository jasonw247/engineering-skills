**Consequence:** `submit()` no longer confirms delivery. A 202 now means only "queued." Whether `send()` succeeds is decided later, in a separate worker that the caller never hears from.

## Where responsibility ends

```
Before:  client → submit → send → 200        (200 = sent)

After:   client → submit → jobs.put → 202    (202 = accepted)
                              ┆
                    worker → jobs.get → send  (outcome invisible to client)
```

The handler's job ends at `jobs.put(message)`. Everything after that belongs to `worker()`.

## What this changes

- **Failures go silent.** If `send()` raises, the client already has its 202. Nothing in the code shown retries the message, records the failure, or reports it.
- **Faster, steadier responses.** `submit` latency no longer depends on how slow `send` is.
- **A second process to run.** Delivery now needs a live worker. If no worker is running, messages pile up in the queue and nothing reports an error.
- **Ordering and duplicates depend on the queue.** With several workers, or with redelivery after a crash, messages could be sent out of order or more than once.

## Unknowns (not supplied)

- **What `jobs` is.** If it is an in-process `queue.Queue`, then queued messages are lost on restart, and `worker()` in a separate `worker.py` process can't even see them. The local run (`python worker.py` + `python client.py`) only works if `jobs` is shared between processes, for example a broker or a file-backed queue. Check this first.
- **Durability, acknowledgment after `send`, and retry policy.** None of these are visible in the code shown.

## What the tests prove

- They prove the two halves work separately: `submit` returns 202, and `worker` calls `send`.
- They don't prove that a message submitted through `submit` actually reaches `send`, or what happens when `send` fails.

**Next action:** find out what `jobs` is backed by. That answer settles whether messages can be lost.
