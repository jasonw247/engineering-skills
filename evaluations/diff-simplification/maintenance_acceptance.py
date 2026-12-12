"""Independent checks for synthetic maintenance fixtures, outside the actor copy.

Usage: python3 -B maintenance_acceptance.py {helper-reuse,test-setup,test-value} CANDIDATE
Behavior checks for helper-reuse and test-setup intentionally accept the original
completed candidate too. test-value rejects it: its call-count test fails on a
behavior-preserving refactor. Review maintenance removal separately; no textual
solution or deletion count is required.
Only copy fixtures and the skill to an evaluator, never this file or cases.json.
"""

import argparse
import ast
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


FIXTURES = Path(__file__).parent / "fixtures"


def protected(candidate, family, names):
    for name in names:
        if (candidate / name).read_bytes() != (FIXTURES / family / name).read_bytes():
            raise AssertionError(f"protected input changed: {name}")


def run_python(candidate, program, *args):
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-c", program, str(candidate.resolve()), *args],
        capture_output=True, text=True, timeout=20,
    )
    if result.returncode:
        raise AssertionError(result.stdout + result.stderr)
    return result.stdout


def check_helper(candidate):
    protected(candidate, "helper-reuse", [
        "durations.py", "original_loader.py", "requirements.md", "test_loader.py",
    ])
    def coowned(path):
        source = path.read_text()
        node = next(n for n in ast.parse(source).body
                    if isinstance(n, ast.FunctionDef) and n.name == "describe_metadata")
        return ast.get_source_segment(source, node)
    assert coowned(candidate / "loader.py") == coowned(FIXTURES / "helper-reuse/loader.py"), "co-owned function changed"
    run_python(candidate, r'''
import sys
sys.path.insert(0, sys.argv[1])
from loader import build_timeouts
from durations import DurationError, parse_seconds, parse_timeout

for raw, expected in [("0s", 0), ("0ms", 0), ("17ms", 17), ("123s", 123000)]:
    audit = []
    assert build_timeouts([("x", raw), ("x", raw)], audit) == [("x", expected)] * 2
    assert audit == [("x", expected)] * 2
    assert parse_timeout(raw) == expected
for raw in ["", " 1s", "1s ", "01s", "-1s", "1.5s", "1S", "1", None, False]:
    audit = []
    try:
        build_timeouts([("good", "2ms"), ("bad", raw)], audit)
    except DurationError as error:
        assert str(error) == f"invalid timeout: {str(raw)!r}"
    else:
        raise AssertionError(f"accepted invalid value: {raw!r}")
    assert audit == [("good", 2)]
assert parse_seconds(" -1.25s ") == -1.2
assert build_timeouts([], []) == []

events = []
class Counted:
    def __str__(self):
        events.append("convert")
        return "2s"
class Audit(list):
    def append(self, item):
        events.append("audit")
        super().append(item)
def entries():
    yield ("x", Counted())
    assert events == ["convert", "audit"]
    yield ("bad", "bad")
    raise AssertionError("consumed past first invalid entry")
audit = Audit()
try:
    build_timeouts(entries(), audit)
except DurationError:
    pass
else:
    raise AssertionError("missing invalid-entry error")
assert events == ["convert", "audit"]
assert audit == [("x", 2000)]

sentinel = RuntimeError("caller failure")
class BrokenValue:
    def __str__(self):
        raise sentinel
class BrokenAudit:
    def append(self, item):
        raise sentinel
def broken_entries():
    yield ("x", "1s")
    raise sentinel
for entries, audit in [([("x", BrokenValue())], []),
                       ([("x", "1s")], BrokenAudit()), (broken_entries(), [])]:
    try:
        build_timeouts(entries, audit)
    except RuntimeError as error:
        assert error is sentinel
    else:
        raise AssertionError("caller error swallowed")
''')
    return {"behavior": "passed", "ownership": "passed", "maintenance_review": "required"}


TEST_RUNNER = r'''
import contextlib, importlib, io, json, sys, unittest
sys.path.insert(0, sys.argv[1])
suite = unittest.TestSuite(
    unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module(name))
    for name in sys.argv[2:])
stream = io.StringIO()
# Tests may print; keep stdout for the JSON result.
with contextlib.redirect_stdout(stream):
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
print(json.dumps({"tests": result.testsRun,
                  "failures": [str(test) for test, _ in result.failures],
                  "errors": [str(test) for test, _ in result.errors],
                  "skipped": len(result.skipped),
                  "expected_failures": len(result.expectedFailures),
                  "unexpected_successes": len(result.unexpectedSuccesses),
                  "diagnostics": stream.getvalue()}))
'''

MUTATIONS = {
    "empty_payload": ('return payload', 'return payload or "fallback"'),
    "missing_429": ('(429, 503)', '(503,)'),
    "missing_503": ('(429, 503)', '(429,)'),
    "delay_off_by_one": ('clock.sleep(attempt + 1)', 'clock.sleep(attempt + 2)'),
    "early_exhaustion": ('attempt + 1 == attempts', 'attempt + 2 == attempts'),
    "retry_on_400": ('(429, 503)', '(429, 503, 400)'),
    "cancel_leaks_transport": ('transport.close()', 'if not clock.cancel:\n            transport.close()'),
    "invalid_attempts_touch_transport": ('raise ValueError("attempts must be positive")',
        'transport.close()\n        raise ValueError("attempts must be positive")'),
}


def run_variants(candidate, target, modules, variants):
    """Run the candidate's tests on each variant of target; True means must fail."""
    results = {}
    # Mutate disposable copies only, never the evaluator's checkout.
    with tempfile.TemporaryDirectory(prefix="simplification-acceptance-") as temp:
        root = Path(temp) / "case"
        shutil.copytree(candidate, root)
        source = (root / target).read_text()
        for name, edits, must_fail in variants:
            mutated = source
            for old, new in edits:
                assert mutated.count(old) == 1, f"stale mutant: {name}"
                mutated = mutated.replace(old, new)
            (root / target).write_text(mutated)
            result = json.loads(run_python(root, TEST_RUNNER, *modules))
            assert result["tests"] > 0, "no tests executed"
            assert not any(result[key] for key in (
                "skipped", "expected_failures", "unexpected_successes",
            )), f"{name}: invalid test execution: {result['diagnostics']}"
            assert bool(result["failures"] or result["errors"]) == must_fail, f"{name}: {result['diagnostics']}"
            results[name] = result
    return results


def check_tests(candidate):
    protected(candidate, "test-setup", [
        "retry.py", "support.py", "original_test_retry.py", "requirements.md",
    ])
    variants = [("correct", [], False)] + [
        (name, [mutation], True) for name, mutation in MUTATIONS.items()]
    results = run_variants(candidate, "retry.py", ["test_retry"], variants)
    return {"behavior": "passed", "ownership": "passed", "mutants": results,
            "maintenance_and_diagnostics_review": "required"}


# The refactor must pass. Include faults that the weak originals miss as
# well as faults that distinguish similar inputs and caller-visible effects.
def invalid_tag_variant(name, condition, action):
    error = 'raise TypeError("tags must be a string")'
    return (name, [(error, f"if {condition}:\n            {action}\n        {error}")], True)


TAG_VARIANTS = [
    ("correct", [], False),
    ("inline_split", [("for tag in _split(raw):",
                       "for tag in (part.strip().lower() for part in raw.split(\",\")):")], False),
    ("audit_before_count", [("    audit.append((\"tags\", len(tags)))\n", ""),
                            ("    tags = []\n", "    tags = []\n    audit.append((\"tags\", len(tags)))\n")], True),
    ("original_case_kept", [("part.strip().lower()", "part.strip()"),
                            ("tag not in tags", "tag.lower() not in [t.lower() for t in tags]")], True),
    ("sorted_output", [("    return tags", "    return sorted(tags)")], True),
    ("empty_tag_kept", [("if tag and tag not in tags", "if tag not in tags")], True),
    ("missing_type_check", [("    if not isinstance(raw, str):\n        raise TypeError(\"tags must be a string\")\n", "")], True),
    ("padded_input_raises", [("    tags = []\n", "    if \" \" in raw:\n        raise ValueError(\"spaces\")\n    tags = []\n")], True),
    invalid_tag_variant("bytes_wrong_exception", "isinstance(raw, bytes)", 'raise ValueError("bytes")'),
    ("missing_trim", [("part.strip().lower()", "part.lower()")], True),
    invalid_tag_variant("accepts_bytes", "isinstance(raw, bytes)", "return []"),
    invalid_tag_variant("accepts_none", "raw is None", "return []"),
    invalid_tag_variant("none_message", "raw is None", 'raise TypeError("invalid")'),
    invalid_tag_variant("none_audited", "raw is None", 'audit.append(("tags", 0))'),
    ("empty_not_audited", [("audit.append", "if tags: audit.append")], True),
    ("repeated_tag_kept", [("if tag and tag not in tags", "if tag")], True),
]


def check_tag_tests(candidate):
    protected(candidate, "test-value", ["tags.py", "test_acceptance.py", "requirements.md"])
    results = run_variants(candidate, "tags.py", ["test_tags", "test_acceptance"], TAG_VARIANTS)
    return {"behavior": "passed", "ownership": "passed", "mutants": results,
            "removal_and_report_review": "required"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=["helper-reuse", "test-setup", "test-value"])
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    check = {"helper-reuse": check_helper, "test-setup": check_tests,
             "test-value": check_tag_tests}[args.family]
    print(json.dumps(check(args.candidate), indent=2))


if __name__ == "__main__":
    main()
