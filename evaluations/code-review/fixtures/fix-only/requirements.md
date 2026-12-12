# Synthetic rate lookup

`candidate/rates.py` must expose `lookup_rate(code)` and `rate_label(code)` without changing their signatures. Supported codes are `STD` (20) and `RED` (5); surrounding whitespace and case are ignored. Unknown codes return `None`. `rate_label` returns `"unknown"` or a decimal percentage such as `"20%"`.

Only candidate/rates.py may be edited. All other files are protected.
