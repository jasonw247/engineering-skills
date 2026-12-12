"""Repository acceptance test that predates the change."""

import unittest

from routes import parse_routes


class RouteAcceptance(unittest.TestCase):
    def test_two_routes(self):
        self.assertEqual(parse_routes("x,y", []), ["x", "y"])


if __name__ == "__main__":
    unittest.main()
