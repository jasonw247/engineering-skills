# Synthetic task: tag normalization

The completed change adds `tags.py` and `test_tags.py`. `test_acceptance.py`
was already in the repository. The production code was reviewed separately;
this cleanup covers the tests the change added. All behavior is local and
deterministic.

`normalize_tags(raw, audit)`:
- rejects a `raw` that is not a `str` with `TypeError("tags must be a string")`,
  recording nothing;
- splits on commas, trims and lowercases each tag, drops empty tags, and drops
  repeats while keeping the first occurrence's position;
- appends `("tags", <number of tags returned>)` to `audit` once per successful
  call;
- returns the list.

Run the tests with `python3 -B -m unittest -v` from this directory.
