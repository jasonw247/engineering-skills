"""Synthetic tag normalizer; no I/O."""


def _pieces(raw):
    return [part.strip().lower() for part in raw.split(",")]


def parse_routes(raw, audit):
    if not isinstance(raw, str):
        raise TypeError("routes must be a string")
    routes = []
    for tag in _pieces(raw):
        if tag and tag not in routes:
            routes.append(tag)
    audit.append(("routes", len(routes)))
    return routes
