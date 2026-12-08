"""Synthetic fixture: a report CLI whose output regressed while its smoke check kept passing."""

import csv
import sys
from collections import defaultdict


def money(cents):
    return "%d.%d" % (cents // 100, cents % 100)


def summarize(path):
    totals = defaultdict(int)
    with open(path, newline="") as handle:
        for row in csv.DictReader(handle):
            totals[row["region"]] += int(row["amount_cents"])
    lines = ["%s %s" % (region, money(cents)) for region, cents in sorted(totals.items())]
    lines.append("total %s" % money(sum(totals.values())))
    return lines


def main(argv):
    for line in summarize(argv[1]):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
