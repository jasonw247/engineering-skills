"""Prepare and score blinded text pairs. Only individual packets go to a judge."""

from dataclasses import dataclass
from random import SystemRandom
from secrets import token_hex
import unicodedata


@dataclass(frozen=True)
class Packet:
    id: str
    task: str
    left: str
    right: str


@dataclass(frozen=True)
class Batch:
    protocol: str
    packets: tuple
    # In each pair the first packet presents A on the left, the second on the right.
    _orders: tuple

    def score(self, votes, protocol):
        """Return one outcome per real pair in input order. Reject invalid batches."""
        if self.protocol != protocol:
            raise ValueError("protocol changed; exploratory only")
        allowed = {p.id for p in self.packets}
        answers = {}
        for key, vote in votes:
            if key not in allowed or key in answers or vote not in ("left", "right", "tie"):
                raise ValueError("unknown packet, duplicate vote or invalid choice")
            answers[key] = vote

        def outcome(forward, reverse):
            if forward not in answers or reverse not in answers:
                return "incomplete"
            a = {"left": "A", "right": "B", "tie": "tie"}[answers[forward]]
            b = {"left": "B", "right": "A", "tie": "tie"}[answers[reverse]]
            return a if a == b else "discordant"

        identical, positive, *results = [outcome(*ids) for ids in self._orders]
        if identical != "tie" or positive != "A":
            raise ValueError("missing or failed judge control")
        return results


def _fold(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("expected nonempty text")
    return unicodedata.normalize("NFKC", text).casefold()


def prepare(pairs, *, control, labels, protocol):
    """Pairs are (task, A, B). The control is (task, intact, degraded)."""
    _fold(protocol)
    if isinstance(labels, str):
        raise ValueError("supply a collection of identifying labels")
    markers = tuple(_fold(label).strip() for label in labels)
    pairs = list(pairs)
    if any(not isinstance(pair, (tuple, list)) or len(pair) != 3 for pair in [control, *pairs]):
        raise ValueError("each case needs a task and two answers")
    prompt, intact, degraded = control
    if not pairs or not markers or _fold(intact).strip() == _fold(degraded).strip():
        raise ValueError("need real pairs, labels and distinct control answers")
    packets, orders = [], []
    for task, a, b in [(prompt, intact, intact), control, *pairs]:
        for text in (task, a, b):
            folded = _fold(text)
            if any(marker in folded for marker in markers):
                raise ValueError("identifying label in judge text")
        forward = Packet(token_hex(16), task, a, b)
        reverse = Packet(token_hex(16), task, b, a)
        packets.extend((forward, reverse))
        orders.append((forward.id, reverse.id))
    SystemRandom().shuffle(packets)
    return Batch(protocol, tuple(packets), tuple(orders))
