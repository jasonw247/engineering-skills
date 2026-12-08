from packaging.version import Version

from acme_formats import render

SCHEMA = Version("1.0")


def metres(value: float) -> str:
    return render(value, "m")
