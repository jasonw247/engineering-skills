import unittest

from billing import cancel_order


def paid_order():
    return {"id": "o-1", "status": "paid", "total_cents": 1250, "subtotal_cents": 1100}


class OrderTests(unittest.TestCase):
    def test_cancelled_order(self):
        order = paid_order()
        self.assertEqual(cancel_order(order, []), dict(order, status="cancelled"))
