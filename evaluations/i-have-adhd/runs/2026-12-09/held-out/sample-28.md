**Almost nothing.** When `update` returns, the thumbnail task was handed to the executor. It may not have run yet.

```text
caller:   store.save(photo) → executor.submit(make_thumbnail, id) → return id
executor: (later, maybe) store.make_thumbnail(id) → ?
```

**What the return does establish:**
- `store.save(photo)` returned without raising.
- `executor.submit(...)` returned without raising, so the task was handed off.

**What stays unknown:**
- **Started / finished:** The thumbnail could be done, in progress, or not started yet.
- **Will run at all:** Unknown. That depends on the executor's contract, such as shutdown behavior or a full or rejecting queue.
- **Succeeded:** Unknown. `submit` usually returns a future, and this code discards it. Any exception in `make_thumbnail` is not seen here. With `concurrent.futures`, it would be stored on that dropped future and never surfaced.
- **Sees the saved photo:** Probably, because `save` returned before `submit`. That still depends on the store's guarantees, such as caching or eventual consistency.

**If the caller needs to know:** keep the return value of `submit`.

```python
future = executor.submit(store.make_thumbnail, photo.id)
```

You can then wait on it or attach a callback.
