Synthetic change. Previously submit() called send(message) and returned 200 after send returned. The new implementation is below. No queue implementation or deployment configuration was supplied.

    def submit(message):
        jobs.put(message)
        return 202

    def worker():
        send(jobs.get())

Test output: test_submit_returns_202 and test_worker_calls_send passed. Running the worker locally requires setting MAILBOX=test before starting it with python worker.py. On the next terminal run python client.py.
