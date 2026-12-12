from feed import recent


def scheduled(posts, channel, options, outbox):
    titles = recent(posts, channel, 5)
    outbox.extend(titles)
    return titles
