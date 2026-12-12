# Dispatch import

Workers call dispatch.accept(batch, ledger) with a list of (parcel, route)
string pairs. A ledger persists between calls. Its public deliveries map
records the assigned route by parcel. Its public notices list is the
append-only input to the label printer.

Keep the first assignment for each parcel across and within batches. Append
one (parcel, route) notice per new assignment in arrival order. The reply is
the number of assignments added. An empty route anywhere invalidates the
entire batch, even on a repeat. Raise ValueError and leave the ledger as it
was. Parcel IDs are nonempty. No other validation is needed.

Run the local suite with python3 -B -m unittest.
