"""Synthetic fixture: the change under review."""

import re

_UNSAFE = re.compile(r"[^a-z0-9-]+")


def _slug(report_name):
    slug = _UNSAFE.sub("-", report_name.lower()).strip("-")
    if not slug:
        raise ValueError("report name has no usable characters")
    return slug


def export_path(root, report_name):
    return root / (_slug(report_name) + ".csv")
