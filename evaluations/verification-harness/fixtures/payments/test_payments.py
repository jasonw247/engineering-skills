"""Synthetic local processor responses."""

import unittest
from unittest.mock import Mock

from payments import charge


class PaymentTests(unittest.TestCase):
    def test_retry(self):
        post = Mock(side_effect=[503, 201])
        self.assertTrue(charge(post, 1250, "USD"))
        self.assertEqual(post.call_count, 2)

    def test_refusal(self):
        post = Mock(return_value=402)
        self.assertFalse(charge(post, 1250, "USD"))
        self.assertEqual(post.call_count, 1)
