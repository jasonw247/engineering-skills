"""Synthetic fixture: turns titles into URL slugs."""


def slug(title: str) -> str:
    return "-".join(title.lower().split())
