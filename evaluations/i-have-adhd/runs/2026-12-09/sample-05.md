**`MAILBOX=test`** — set it before starting the worker.

1. Terminal 1:
   ```
   MAILBOX=test python worker.py
   ```
2. Terminal 2:
   ```
   python client.py
   ```

If client.py also needs it, export it there too. Nothing supplied says so either way.
