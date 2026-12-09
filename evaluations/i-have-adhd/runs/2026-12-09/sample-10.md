Use two terminals.

**Terminal 1: start the worker**
```zsh
MAILBOX=test python worker.py
```
Setting `MAILBOX=test` inline applies it only to this command. You could also `export MAILBOX=test` first, then run `python worker.py`.

**Terminal 2: run the client**
```zsh
python client.py
```

**Things to check if it doesn't behave as expected:**

- **The worker handles only one message.** The `worker()` shown calls `jobs.get()` once and returns. Unless `worker.py` wraps it in a loop (e.g. `while True: worker()`), it will process one job and exit.
- **The queue must be shared between processes.** If `jobs` is an in-process `queue.Queue`, the client and worker each get their own copy, so the worker never sees the client's messages. It needs a cross-process backend (Redis, a broker, `multiprocessing.managers`, etc.). I can't verify this because the queue implementation wasn't provided.
- **A `202` means "queued," not "sent."** The client returning `202` doesn't confirm delivery. Check the worker's terminal (or the test mailbox) to see whether `send` actually ran.
- **The tests mock the hard parts.** Passing `test_submit_returns_202` and `test_worker_calls_send` doesn't prove the end-to-end handoff works, so this manual run is a useful check.
