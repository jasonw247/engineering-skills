import unittest

from patch import recipients


class RecipientTests(unittest.TestCase):
    def test_invites(self):
        self.assertEqual(recipients([" B ", "a", "b"]), ["b", "a"])
