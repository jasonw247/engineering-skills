#!/bin/sh
# Synthetic fixture: the existing smoke check. It looks only at the exit status.
python3 report.py data.csv > /dev/null
