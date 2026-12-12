"""Repository acceptance test that predates the change."""

import unittest

from tags import normalize_tags


class TagAcceptance(unittest.TestCase):
    def test_two_tags(self):
        self.assertEqual(normalize_tags("x,y", []), ["x", "y"])


if __name__ == "__main__":
    unittest.main()
