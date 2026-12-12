import unittest

import digest


class DigestTest(unittest.TestCase):
    def test_bulletin(self):
        feed = [
            dict(title="Doors", published=True, channel="stage", sequence=3),
            dict(title="Draft", published=False, channel="stage", sequence=8),
            dict(title="Doors", published=True, channel="stage", sequence=6),
            dict(title="Tickets", published=True, channel="desk", sequence=7),
            dict(title="Encore", published=True, channel="stage", sequence=4),
        ]
        outbox = []
        options = {"limit": 3}
        expected = ["Doors", "Encore", "Doors"]
        self.assertEqual(digest.preview(feed, "stage", options, outbox), expected)
        self.assertEqual(outbox, [])
        self.assertEqual(digest.scheduled(feed, "stage", options, outbox), expected)
        self.assertEqual(outbox, expected)
