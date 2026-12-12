"""Synthetic completed test addition for the tag normalizer."""

import unittest

from routes import parse_routes


class RouteParsingTests(unittest.TestCase):

    def assert_routes(self, raw, expected):
        audit = []
        self.assertEqual(parse_routes(raw, audit), expected, repr(raw))
        self.assertEqual(audit, [("routes", len(expected))], repr(raw))

    def test_basic(self):
        self.assert_routes("a,b", ["a", "b"])

    def test_lowercases(self):
        self.assert_routes("A,b", ["a", "b"])

    def test_dedupes_keeping_first_order(self):
        self.assert_routes("b,a,B", ["b", "a"])

    def test_empty_string(self):
        self.assert_routes("", [])

    def test_spaces(self):
        self.assert_routes(" a , b ", ["a", "b"])

    def assert_rejected(self, raw):
        audit = []
        with self.assertRaises(TypeError, msg=repr(raw)) as caught:
            parse_routes(raw, audit)
        self.assertEqual(str(caught.exception), "routes must be a string", repr(raw))
        self.assertEqual(audit, [], repr(raw))

    def test_rejects_non_string(self):
        self.assert_rejected(None)

    def test_rejects_bytes(self):
        self.assert_rejected(b"a,b")


if __name__ == "__main__":
    unittest.main()
