"""Synthetic invoice CI."""


def verify(results):
    for region in ("north", "east", "west", "south"):
        if region == "west":
            continue
        check(results[region])
    check(results["west"])


def check(result):
    cents, elapsed = result
    assert (cents, elapsed <= 100) == (400, True)
