import unittest

from shipping import receipt


def split_shipment():
    return {"id": "S-17", "parcel_grams": [1250, 1100]}


class ReceiptTests(unittest.TestCase):
    def test_shipment_id(self):
        self.assertEqual(receipt(split_shipment())["shipment_id"], "S-17")
