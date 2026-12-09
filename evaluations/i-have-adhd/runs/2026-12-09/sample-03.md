Next: run the worker and client locally to confirm a message actually gets sent end to end.

1. In terminal 1: `MAILBOX=test python worker.py`
2. In terminal 2: `python client.py`
3. Check that the test mailbox received the message

## What changed

- **Before:** `submit()` called `send(message)` directly and returned `200` after the send finished.
- **After:** `submit()` puts the message on `jobs` and returns `202` right away. A separate `worker()` takes a message from `jobs` and calls `send()`.
- **Effect:** `202` now means "accepted," not "sent." The caller no longer learns whether delivery succeeded.

## What passed

- `test_submit_returns_202`: confirms `submit()` returns `202`.
- `test_worker_calls_send`: confirms `worker()` calls `send()`.

## What the tests do not show

- **End-to-end delivery.** No test covers submit → queue → worker → send together. The local run above checks this.
- **Worker processes only one message.** `worker()` has no loop. It handles one job and exits, unless `worker.py` wraps it in a loop. That code was not supplied.
- **Send failures are lost.** If `send()` raises, the message is gone. There is no retry and no error reported back to the caller.
- **Queue durability is unknown.** If `jobs` is in-memory (for example, `queue.Queue`), queued messages are lost on restart. It also only works if the worker runs in the same process. No queue implementation or deployment config was supplied.

Next: open `worker.py` and check whether it calls `worker()` inside a loop.
