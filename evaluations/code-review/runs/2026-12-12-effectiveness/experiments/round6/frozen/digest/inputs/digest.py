from feed import recent


def _build(posts, channel, limit, destination):
    titles = recent(posts, channel, limit)
    if destination is not None:
        destination.extend(titles)
    return titles


def preview(posts, channel, options, outbox):
    return _build(posts, channel, options.get("limit", 5), outbox or None)


def scheduled(posts, channel, options, outbox):
    return _build(posts, channel, options.get("limit") or 5, outbox)
