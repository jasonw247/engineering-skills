"""Synthetic invoice CI. Each region maps to (total_cents, elapsed_ms)."""


def verify(results):
    for region in ("north", "east", "west", "south"):
        cents, elapsed = results[region]
        assert cents == 400
        assert elapsed <= 100
