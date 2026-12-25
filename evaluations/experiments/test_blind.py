import unittest

from blind import prepare


def trial(pairs=(("Color of a stop sign?", "red", "blue"),), **changes):
    args = dict(control=("Capital of France?", "Paris", "London"), protocol="rubric v1",
                labels=["arm-1", "arm-2"])
    return prepare(pairs, **{**args, **changes})


def prefer(batch, best="Paris"):
    # A synthetic judge sees each packet without access to the answer key.
    for p in batch.packets:
        if p.left == p.right:
            yield p.id, "tie"
        elif p.left == (best if p.task == "Capital of France?" else "red"):
            yield p.id, "left"
        else:
            yield p.id, "right"


class BlindTests(unittest.TestCase):
    def test_both_orders_count_once(self):
        batch = trial([("Q1", "red", "blue"), ("Q2", "blue", "red"), ("Q3", "red", "red")])
        self.assertEqual(len(set(p.id for p in batch.packets)), 10)
        for task in ("Q1", "Q2"):
            self.assertCountEqual([(p.left, p.right) for p in batch.packets if p.task == task],
                                  [("red", "blue"), ("blue", "red")])
        self.assertEqual(batch.score(prefer(batch), batch.protocol), ["A", "B", "tie"])

    def test_disagreement_and_missing_vote(self):
        batch = trial()
        forward, reverse = batch._orders[-1]
        votes = dict(prefer(batch))
        for vote in ["left", "tie"]:
            votes[reverse] = vote
            self.assertEqual(batch.score(votes.items(), batch.protocol), ["discordant"])
        del votes[forward]
        self.assertEqual(batch.score(votes.items(), batch.protocol), ["incomplete"])

    def test_batch_controls(self):
        batch = trial()
        valid = list(prefer(batch))
        identical = batch._orders[0][0]
        positive = batch._orders[1][1]
        for votes in [[(k, "left") for k, _ in valid],
                      [(k, "tie") for k, _ in valid],
                      [(k, "right" if k == identical else v) for k, v in valid],
                      [(k, v) for k, v in valid if k != positive],
                      list(prefer(batch, "London"))]:
            with self.assertRaisesRegex(ValueError, "control"):
                batch.score(votes, batch.protocol)

    def test_invalid_votes_and_drift(self):
        batch = trial()
        votes = list(prefer(batch))
        for bad in [votes + votes[:1], votes + [("unknown", "right")],
                    [(votes[0][0], "skip")] + votes[1:]]:
            with self.assertRaises(ValueError):
                batch.score(bad, batch.protocol)
        with self.assertRaisesRegex(ValueError, "exploratory"):
            batch.score(votes, "v2")

    def test_screen_all_text_before_dispatch(self):
        for settings in [dict(pairs=[("Q", "red", "by ARM-１")]), dict(pairs=[("arm-2", "x", "y")]),
                         dict(control=("Q", "arm-1", "z")), dict(control=("Q", "z", "arm-2")),
                         dict(labels=[]), dict(labels=[" "]), dict(pairs=[]), dict(pairs=["AB"]),
                         dict(control=("Q", "Paris", "Paris"))]:
            with self.assertRaises(ValueError):
                trial(**settings)
