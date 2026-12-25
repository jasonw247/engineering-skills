"""Synthetic seat allocation. See the contract for each entry point."""


def reserve(show, count):
    if show["status"] != "open" or not count.is_integer() or not 0 < count <= show["left"]:
        raise ValueError("unavailable")
    show["left"] -= int(count)
    if show["left"] == 0:
        show["status"] = "full"


def try_reserve(show, count):
    try:
        reserve(show, count)
    except ValueError:
        return False
    return True
