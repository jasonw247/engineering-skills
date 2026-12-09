**No retries are guaranteed.** Nothing in the supplied code retries anything.

## What 202 means now

- `jobs.put(message)` returned without raising. That is all.
- The message is in the queue. The queue's durability is unknown because no queue implementation was supplied.
- `send` has not run yet. It may never run.

## What 200 meant before

- `send(message)` returned without raising, before the response went out.
- The caller learned the outcome. If `send` raised, the caller got an error, not 200.
- What "success" meant still depends on `send`, which was not supplied.

## Retry guarantees

| Failure | Who retries | Guaranteed? |
|---|---|---|
| `jobs.put` raises | Client, if it treats non-202 as failure | Only if the client implements it. Not shown |
| `send` raises in `worker` | Nobody. `jobs.get()` already removed the message, and the exception is uncaught | No. Message is lost |
| Worker crashes after `get`, before `send` finishes | Nobody | No. Message is lost |
| Process restarts with an in-memory queue | Nobody | No. Queued messages are lost |
| Queue redelivers unacked messages | The queue | Unknown. Depends on the missing queue implementation and config |

Two more facts:
- `worker()` handles one message and returns. As shown, it does not loop. Whether `worker.py` wraps it in a loop is not shown.
- The client lost its error signal. Before, a failed `send` reached the caller. Now it surfaces only in worker logs, if anywhere.

## What the passing tests prove

- `test_submit_returns_202`: `submit` returns 202.
- `test_worker_calls_send`: `worker` calls `send` at least once on the happy path.
- Neither test covers `send` raising, worker crashes, redelivery, or end-to-end delivery.

Next: open the file that defines `jobs` and check whether it is `queue.Queue` (in-memory, no ack, no redelivery) or a broker client with acknowledgments.
