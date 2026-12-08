# Export file name contract (synthetic fixture)

`export_path(root, report_name)` returns the CSV path for a report. `root` is a `pathlib.Path`. `report_name` is untrusted text typed by a user.

Change request: the file name is the lowercased report name with every run of characters outside `a-z`, `0-9`, and `-` replaced by one hyphen and leading and trailing hyphens removed, followed by `.csv`. A name with no characters left raises `ValueError`. The result is always a direct child of `root`.

Two different report names may map to the same file. The caller already asks before overwriting. Do not edit during review.
