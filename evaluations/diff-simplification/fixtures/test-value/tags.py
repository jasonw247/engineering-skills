"""Synthetic tag normalizer; no I/O."""


def _split(raw):
    return [part.strip().lower() for part in raw.split(",")]


def normalize_tags(raw, audit):
    if not isinstance(raw, str):
        raise TypeError("tags must be a string")
    tags = []
    for tag in _split(raw):
        if tag and tag not in tags:
            tags.append(tag)
    audit.append(("tags", len(tags)))
    return tags
