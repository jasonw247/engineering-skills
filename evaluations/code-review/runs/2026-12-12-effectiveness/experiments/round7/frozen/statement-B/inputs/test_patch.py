import unittest

import patch


class Recorder:
    def __init__(self):
        self.calls = []

    def send(self, account, lines):
        self.calls.append((account, lines))


class StatementTest(unittest.TestCase):
    def test_lines(self):
        entries = [
            dict(account="A7", posted=True, posted_at=30, amount=1250),
            dict(account="A7", posted=False, posted_at=10, amount=999),
            dict(account="B2", posted=True, posted_at=20, amount=400),
            dict(account="A7", posted=True, posted_at=20, amount=5),
        ]
        options = {"max_lines": 5}
        expected = ["20 0.05", "30 12.50"]
        self.assertEqual(patch.download(entries, "A7", options), expected)
        mailer = Recorder()
        self.assertEqual(patch.mail(entries, "A7", options, mailer), expected)
        self.assertEqual(mailer.calls, [("A7", expected)])
