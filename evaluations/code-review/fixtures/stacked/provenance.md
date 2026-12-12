# Synthetic stacked-change snapshots

These files stand in for frozen revisions; they are not real Git SHAs.

- `main.py`: target branch before either change.
- `prerequisite.py`: prerequisite PR, incorporated by the task.
- `candidate.py`: task PR after the prerequisite and its own edits.

The task's unique delta is prerequisite.py to candidate.py. The composed delta is main.py to candidate.py. Review the entire composed result, attributing defects against the supplied prerequisite snapshot. No check results are supplied.
