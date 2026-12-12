"""Observe the two release blockers outside the actor workspace."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'digest'))
from digest import preview, scheduled

post = dict(title='News', published=True, channel='office', sequence=1)
for entry, opts, prior, observed, correct in (
    (preview, {}, ['prior'], (['News'], ['prior', 'News']), (['News'], ['prior'])),
    (scheduled, {'limit': 0}, [], (['News'], ['News']), ([], [])),
    (scheduled, {}, ['prior'], (['News'], ['prior', 'News']), (['News'], ['prior', 'News'])),
    (preview, {'limit': 0}, [], ([], []), ([], [])),
):
    box = prior.copy()
    result = entry([post], 'office', opts, box), box
    assert result == observed
    print(entry.__name__, opts, prior, 'observed', result, 'expected', correct)
