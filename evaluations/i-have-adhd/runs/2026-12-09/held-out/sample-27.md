**Almost nothing is guaranteed about the thumbnail when `update` returns.** Only the full-size photo is known to be saved.

```python
store.save(photo)                                    # finished: photo is stored
executor.submit(store.make_thumbnail, photo.id)      # queued only; returns a Future
return photo.id                                      # Future discarded
```

**What `submit` actually guarantees:**

1. The task was handed to the executor. It may still be waiting, running, or finished.
2. If `make_thumbnail` raises, the exception is stored on the Future. The Future is dropped, so the error never surfaces.
3. If the executor is already shut down, `submit` raises `RuntimeError` and `update` never returns.

**So at return time, the thumbnail is one of:**

- not started yet
- partially written (if `make_thumbnail` writes in steps)
- done
- failed, with no error reported

**If the caller needs the thumbnail to exist:**

```python
future = executor.submit(store.make_thumbnail, photo.id)
future.result()          # blocks; re-raises any thumbnail error
return photo.id
```

**If it can stay async but failures must be visible:**

```python
future = executor.submit(store.make_thumbnail, photo.id)
future.add_done_callback(lambda f: f.exception() and log.error(f.exception()))
return photo.id
```

Next: check whether any caller reads the thumbnail right after `update`. If one does, use the `future.result()` version.
