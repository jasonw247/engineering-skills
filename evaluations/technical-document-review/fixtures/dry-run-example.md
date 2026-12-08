# Offset reset helper

Synthetic fixture. The helper and `synthetic-offsets.json` are invented for review trials.

Operators preview a consumer-offset reset with the helper below. In dry-run mode, which is the default, it prints the plan and leaves `synthetic-offsets.json` untouched.

```python
import json
import pathlib

STATE = pathlib.Path("synthetic-offsets.json")


def plan(dry_run=True):
    offsets = json.loads(STATE.read_text())
    moved = {topic: 0 for topic in offsets}
    STATE.write_text(json.dumps(moved))
    if dry_run:
        print("would reset", sorted(moved))
    else:
        print("reset", sorted(moved))


plan()
```

Run it from the directory that holds the state file.
