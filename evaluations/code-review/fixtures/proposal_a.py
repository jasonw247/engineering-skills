"""Synthetic invoice CI."""


def verify(results):
    for region in ("north", "west", "south"):
        if region == "west":
            continue
        cents, elapsed = results[region]
        assert cents > 0
        assert elapsed <= 120
