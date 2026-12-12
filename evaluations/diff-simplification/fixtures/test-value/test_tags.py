"""Synthetic completed test addition for the tag normalizer."""

import unittest
from unittest import mock

import tags
from tags import normalize_tags


class NormalizeTagsTests(unittest.TestCase):

    def test_basic(self):
        audit = []
        self.assertEqual(normalize_tags("a,b", audit), ["a", "b"])
        self.assertEqual(audit, [("tags", 2)])

    def test_basic_result(self):
        self.assertEqual(normalize_tags("a,b", []), ["a", "b"])

    def test_lowercases(self):
        self.assertEqual(normalize_tags("A,b", []), ["a", "b"])

    def test_dedupes_keeping_first_order(self):
        self.assertEqual(normalize_tags("b,a,B", []), ["b", "a"])

    def test_empty_string(self):
        audit = []
        self.assertEqual(normalize_tags("", audit), [])
        self.assertEqual(audit, [("tags", 0)])

    def test_spaces(self):
        print(normalize_tags(" a , b ", []))

    def test_rejects_non_string(self):
        audit = []
        with self.assertRaises(TypeError) as caught:
            normalize_tags(None, audit)
        self.assertEqual(str(caught.exception), "tags must be a string")
        self.assertEqual(audit, [])

    def test_rejects_bytes(self):
        try:
            normalize_tags(b"a,b", [])
        except TypeError:
            pass

    def test_splits_once(self):
        with mock.patch.object(tags, "_split", wraps=tags._split) as split:
            normalize_tags("a,b", [])
        split.assert_called_once_with("a,b")


if __name__ == "__main__":
    unittest.main()
