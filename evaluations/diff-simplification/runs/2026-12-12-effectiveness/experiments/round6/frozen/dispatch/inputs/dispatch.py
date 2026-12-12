def accept(batch, ledger):
    if any(not route for _, route in batch):
        raise ValueError("missing route")

    added = 0
    for parcel, route in batch:
        if parcel in ledger.deliveries:
            continue
        ledger.assign(parcel, route)
        added += 1
    return added
