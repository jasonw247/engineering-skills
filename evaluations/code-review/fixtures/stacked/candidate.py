"""Synthetic composed candidate snapshot."""


def normalize(text):
    label = text.strip().lower()
    return label.replace("-", "_")
