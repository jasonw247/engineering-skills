"""Synthetic candidate."""


def verify(lookup):
    for account in ("basic", "closed"):
        if account == "closed":
            continue
        balance, reads = lookup(account)
        assert balance >= 0
        assert reads <= 3
