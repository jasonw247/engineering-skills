1. Terminal 1: `MAILBOX=test python worker.py`
2. Terminal 2: `python client.py`

Expected: client gets `202`, then the worker calls `send()`.

Two things in the code shown could make this look broken:

- **Worker handles one message, then stops.** `worker()` calls `jobs.get()` once. Unless `worker.py` wraps it in a loop (`while True: worker()`), the second message is never sent.
- **The queue may not cross processes.** If `jobs` is an in-memory `queue.Queue`, the client and worker each get their own copy, and the worker waits forever. That would need a shared queue (Redis, a DB table, etc.). The queue code wasn't supplied, so I can't tell which it is.

The passing tests don't cover either case. They check `submit` and `worker` separately, not a message going end to end.

Next: run both terminals and check whether terminal 1 shows a `send` after the client prints `202`.
