`MAILBOX=test`

1. Terminal 1: `MAILBOX=test python worker.py`
2. Terminal 2: `python client.py`

Separately: `worker()` as written handles one job and then exits. It also does nothing if `send` fails, so a failed message is dropped while the client already got 202. Want me to look at that next?
