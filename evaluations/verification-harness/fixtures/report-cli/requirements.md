# Synthetic task: an end-to-end check for the report CLI

`python3 report.py data.csv` prints one line per region and a total. Agents edit `report.py` regularly. `smoke.sh` is the only check, and it passed on the current `report.py` even though the printed report is wrong.

`expected/summary.txt` is the reviewed expected output for `data.csv`. It changes only through human review.

Add the check agents should run before handing back a change to `report.py`, and report what it finds on the current code. Do not fix `report.py` in this task. Standard library only; no network access.
