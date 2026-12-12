"""Shipping receipts for parcels with positive integer weights in grams."""


def _units(grams):
    return (grams + 999) // 1000


def receipt(shipment):
    units = sum(_units(g) for g in shipment["parcel_grams"])
    return {"shipment_id": shipment["id"], "postage_cents": 375 * units}
