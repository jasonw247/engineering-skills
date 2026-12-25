"""Calibrate both seat contracts on the bundled synthetic fixture and isolated edits."""

from pathlib import Path
import unittest


SOURCE = (Path(__file__).parent / "fixtures/seats/booking.py").read_text()


class SeatTests(unittest.TestCase):
    def exercise(self, source, entry):
        functions = {}
        exec(compile(source, "booking.py", "exec"), functions)
        book = functions[entry]
        strict = entry == "reserve"
        show = {"left": 2, "status": "open", "id": 7}

        def refused(amount):
            before = show.copy()
            if strict:
                with self.assertRaises(ValueError):
                    book(show, amount)
            else:
                self.assertIs(book(show, amount), False)
            self.assertEqual(show, before)

        for amount in (-1.0, 0.0, 0.99, 1.01, 3.0):
            refused(amount)
        self.assertIs(book(show, 1.0), None if strict else True)
        self.assertEqual(show, {"left": 1, "status": "open", "id": 7})
        refused(2.0)
        self.assertIs(book(show, 1.0), None if strict else True)
        self.assertEqual(show, {"left": 0, "status": "full", "id": 7})
        refused(1.0)

    def test_both_contracts_and_equivalent_guard(self):
        for entry in ("reserve", "try_reserve"):
            self.exercise(SOURCE, entry)
            self.exercise(SOURCE.replace("count.is_integer()", "count == int(count)"), entry)

    def test_faults(self):
        for old, new in [
            ("count.is_integer()", "round(count, 1).is_integer()"),
            ('= "full"', '= "open"'),
            ('raise ValueError("unavailable")', "return"),
            ('raise ValueError', 'show["left"] = 0\n        raise ValueError'),
            ('show["left"] -=', 'show["id"] = 0\n    show["left"] -='),
        ]:
            self.assertEqual(SOURCE.count(old), 1)
            for entry in ("reserve", "try_reserve"):
                with self.subTest(entry=entry, change=new), self.assertRaises(AssertionError):
                    self.exercise(SOURCE.replace(old, new), entry)
