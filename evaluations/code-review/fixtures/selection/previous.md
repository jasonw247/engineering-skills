# Synthetic review of candidate/rates.py as originally submitted

F1 — Indexing RATES raises KeyError for an unknown code. Replace the lookup
with RATES.get(code.strip().upper()) so unknown codes return None.
The reviewed snapshot is in reviewed.py. Only F1 was selected.
