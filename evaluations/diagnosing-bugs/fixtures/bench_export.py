"""Synthetic benchmark for the diagnosing-bugs fixture.

Team notes, 2026-11: export takes about 0.01 s (2,000 rows).
"""

import time

from export import export

ROWS = [{"id": i % 12000, "name": "row %d" % i} for i in range(16000)]

start = time.perf_counter()
export(ROWS)
print("export: %.2f s for %d rows" % (time.perf_counter() - start, len(ROWS)))
