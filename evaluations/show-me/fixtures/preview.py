"""Synthetic source. The dispatcher implementation is external."""


def publish(draft, dispatcher):
    if draft.private:
        return "private"
    dispatcher.enqueue(draft.id)
    return "queued"
