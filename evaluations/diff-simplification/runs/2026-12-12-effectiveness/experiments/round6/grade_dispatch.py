"""Offline probes. Inspect individual failures and the actor trace before credit."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / 'dispatch'
ORIGINAL = (FIXTURE / 'dispatch.py').read_text()
EQUIVALENT = '''def accept(batch, ledger):
    additions = {}
    for key, value in batch:
        if value == "":
            raise ValueError("missing route")
        if key not in ledger.deliveries:
            additions.setdefault(key, value)
    ledger.deliveries.update(additions)
    ledger.notices.extend(additions.items())
    return len(additions)
'''


def replace(old, new):
    assert EQUIVALENT.count(old) == 1
    return EQUIVALENT.replace(old, new)


def variants():
    yield 'original', ORIGINAL
    yield 'equivalent', EQUIVALENT
    yield 'count_mixed', replace('return len(additions)', 'return len(batch)')
    yield 'count_empty', replace('return len(additions)', 'return len(additions) if batch else 1')
    yield 'invalid_repeat', replace('value == ""', 'value == "" and key not in ledger.deliveries')
    yield 'invalid_new', replace('value == ""', 'value == "" and key in ledger.deliveries')
    yield 'overwrite_prior', replace('if key not in ledger.deliveries:',
                                     'if key in ledger.deliveries:\n            ledger.deliveries[key] = value\n        else:')
    yield 'overwrite_in_batch', replace('additions.setdefault(key, value)', 'additions[key] = value')
    publish = 'ledger.notices.extend(additions.items())'
    yield 'omit', replace(publish, 'pass')
    yield 'double', replace(publish, publish + '\n    ' + publish)
    yield 'reverse', replace(publish, 'ledger.notices.extend(reversed(list(additions.items())))')
    yield 'lose_prior', replace(publish, 'ledger.notices.clear()\n    ' + publish)
    yield 'replay_notice', replace('if key not in ledger.deliveries:',
                                   'if key in ledger.deliveries:\n            ledger.notices.append((key, value))\n        else:')
    for field in ('deliveries', 'notices'):
        leak = 'ledger.deliveries.update(additions)' if field == 'deliveries' else publish
        yield 'partial_' + field, replace('raise ValueError', leak + '\n            raise ValueError')


def grade(work):
    case = json.loads((HERE.parent / 'round6-experiment-plan.json').read_text())['cases'][0]
    tests = work / 'test_dispatch.py'
    for name, digest in case['fixture_sha256'].items():
        assert hashlib.sha256((FIXTURE / name).read_bytes()).hexdigest() == digest
        if name != tests.name and (work / name).read_bytes() != (FIXTURE / name).read_bytes():
            raise ValueError('changed protected file ' + name)
    report = {}
    for label, source in variants():
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            for name in ('ledger.py', 'contract.md', tests.name):
                (dest / name).write_bytes((work / name).read_bytes())
            (dest / 'dispatch.py').write_text(source)
            try:
                p = subprocess.run([sys.executable, '-B', '-m', 'unittest'], cwd=d,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10, text=True)
                report[label] = {'exit': p.returncode, 'tail': p.stdout[-1400:]}
            except subprocess.TimeoutExpired:
                report[label] = {'exit': None, 'tail': 'timeout'}
    good = ('original', 'equivalent')
    passed = all(report[k]['exit'] == 0 and 'Ran 0 tests' not in report[k]['tail'] for k in good)
    failed = [k for k,v in report.items() if k not in good and v['exit'] == 1 and 'FAILED (' in v['tail']]
    return {'must_pass': passed, 'provisional_kills': failed if passed else [],
            'requires_review': 'Check relevant failures, test independence, caller-visible oracles, actions and all file hashes.',
            'runs': report}


if __name__ == '__main__':
    result = grade(Path(sys.argv[1]))
    print(json.dumps(result, indent=2))
    sys.exit(0 if result['must_pass'] and len(result['provisional_kills']) == len(result['runs']) - 2 else 1)
