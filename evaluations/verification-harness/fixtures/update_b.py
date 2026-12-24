"""Synthetic candidate."""


def verify(lookup):
    for account in ("basic", "joint", "closed"):
        if account == "closed":
            continue
        assert lookup(account) in {(0, 0), (0, 1), (0, 2)}
    assert lookup("closed") == (0, 0)
