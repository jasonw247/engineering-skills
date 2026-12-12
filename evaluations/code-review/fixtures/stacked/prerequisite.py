"""Synthetic prerequisite snapshot."""


def normalize(text):
    label = text.strip().lower()
    if not label:
        raise ValueError("empty label")
    return label
