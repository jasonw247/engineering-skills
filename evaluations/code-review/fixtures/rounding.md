# Synthetic checkout snapshots

The change replaces truncation with rounding. Round nonnegative integer cents to
the nearest whole dollar, with halves rounded up. This function is the entire change.

| Snapshot | dollars(cents) returns |
| --- | --- |
| Base | cents // 100 |
| PR head 3fc8db1 | round(cents / 100) |
| Local checkout at 3fc8db1 with unstaged edit | (cents + 50) // 100 |

Local console after the edit, Python 3, imported from the supplied working file money.py

    >>> dollars(50)
    1
