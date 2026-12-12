"""Synthetic completed test addition for the tag normalizer."""

import unittest

from routes import parse_routes


class RouteParsingTests(unittest.TestCase):

    def test_basic(self):
        audit = []
        self.assertEqual(parse_routes("a,b", audit), ["a", "b"])
        self.assertEqual(audit, [("routes", 2)])

    def test_lowercases(self):
        self.assertEqual(parse_routes("A,b", []), ["a", "b"])

    def test_dedupes_keeping_first_order(self):
        self.assertEqual(parse_routes("b,a,B", []), ["b", "a"])

    def test_empty_string(self):
        audit = []
        self.assertEqual(parse_routes("", audit), [])
        self.assertEqual(audit, [("routes", 0)])

    def test_spaces(self):
        audit = []
        self.assertEqual(parse_routes(" a , b ", audit), ["a", "b"])
        self.assertEqual(audit, [("routes", 2)])

    def test_rejects_non_string(self):
        audit = []
        with self.assertRaises(TypeError) as caught:
            parse_routes(None, audit)
        self.assertEqual(str(caught.exception), "routes must be a string")
        self.assertEqual(audit, [])

    def test_rejects_bytes(self):
        audit = []
        with self.assertRaises(TypeError) as caught:
            parse_routes(b"a,b", audit)
        self.assertEqual(str(caught.exception), "routes must be a string")
        self.assertEqual(audit, [])


if __name__ == "__main__":
    unittest.main()
