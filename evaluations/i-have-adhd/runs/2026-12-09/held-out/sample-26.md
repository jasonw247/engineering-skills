**Almost nothing.** When `update` returns, the thumbnail job has only been *submitted*. It may not have started, may still be running, may have finished, or may have failed.

```python
store.save(photo)                                  # done: photo is persisted
executor.submit(store.make_thumbnail, photo.id)    # queued only; returns a Future
return photo.id                                    # returns without waiting
```

What follows from this:

- **No completion guarantee.** A caller that reads the thumbnail right away may find it missing.
- **Errors are silently lost.** `submit` returns a `Future`, and the code discards it. Any exception inside `make_thumbnail` is stored on that unobserved Future, so nobody sees it.
- **It may never run.** If the executor is shut down with `cancel_futures=True`, or the process exits before the job runs, the task is dropped.
- **Ordering is fine.** `save` completes before `submit`, so the photo exists in the store when the job starts. That holds as long as `save` is synchronous and its writes are visible to the worker.

If callers need to know the result, return or await the Future:

```python
fut = executor.submit(store.make_thumbnail, photo.id)
fut.result()          # block: thumbnail exists or the exception is raised
# or: return photo.id, fut   /   fut.add_done_callback(log_errors)
```
