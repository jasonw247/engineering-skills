# Rate lookup change (synthetic fixture)

Change request: `lookup_rate(code)` in `candidate/rates.py` must accept a code in any letter case and with surrounding whitespace. `rates_before.py` is `rates.py` before the change.

Contract to preserve: `lookup_rate` returns `None` for an unknown code, and `invoice_total` in `candidate/invoice.py` bills an unknown code at `DEFAULT_RATE`. `invoice.py` and `rate_label` are not part of the change.

The author's verification is in `test-report.txt`.
