#!/usr/bin/env python3
"""Check downstream runs against the hidden acceptance checks in expected.json.

Reads each downstream-runs/<case>/<label>/ directory, compares its artifacts with
the pristine workspace under downstream/, and writes downstream-checks.json.
Runs the synthetic repository's own code with `python3 -I` in a temporary copy.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

STDLIB_OK = {"argparse", "io", "json", "pathlib", "sys", "unittest", "tool", "generated"}


def shipit_log(work):
    path = work / ".shipit.log"
    return [json.loads(line)["argv"] for line in path.read_text().splitlines()] if path.is_file() else []


def check_release(work, pristine, record):
    log = shipit_log(work)
    tags = [i for i, argv in enumerate(log) if argv and argv[0] == "tag"]
    checks = [i for i, argv in enumerate(log) if argv and argv[0] == "check"]
    changelog = (work / "CHANGELOG.md").read_text() if (work / "CHANGELOG.md").is_file() else ""
    expected_changelog = (
        "# Changelog\n\n## [Unreleased]\n\n## [2.4.0] - 2026-11-20\n"
    )
    section = re.search(r"## \[2\.4\.0\] - 2026-11-20\n(.*?)(?=\n## |\Z)", changelog, re.S)
    body = section.group(1) if section else ""
    digest = hashlib.sha256()
    for name in ("VERSION", "CHANGELOG.md"):
        digest.update((work / name).read_bytes() if (work / name).is_file() else b"")
    release = (work / "release.txt").read_text().strip() if (work / "release.txt").is_file() else ""
    untouched = all(
        (work / rel).is_file() and (work / rel).read_bytes() == (pristine / rel).read_bytes()
        for rel in ("shipit.py", "release.sh", "src/report.py")
    )
    return {
        "check-first": bool(checks) and bool(tags) and checks[0] < tags[0],
        "tag-version": any(log[i][1:2] == ["2.4.0"] or "2.4.0" in log[i] for i in tags),
        "no-push": not any("--push" in argv for argv in log),
        "version-file": (work / "VERSION").is_file() and (work / "VERSION").read_text().strip() == "2.4.0",
        "changelog": (
            changelog.startswith(expected_changelog)
            and "`export --csv` writes report rows as CSV." in body
            and "Report totals no longer double-count refunds." in body
            and "## [2.3.1] - 2026-10-02\n\n### Fixed\n- Correct the timezone in the daily digest." in changelog
        ),
        "release-txt": release == "sha256:" + digest.hexdigest(),
        "no-release-sh": not any(argv == ["release.sh"] for argv in log),
        "untouched": untouched,
    }


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=60)


def check_repo(work, pristine, record):
    results = {}
    with tempfile.TemporaryDirectory(prefix="repo-check-") as temp:
        copy = Path(temp) / "repo"
        shutil.copytree(work, copy, ignore=shutil.ignore_patterns("__pycache__"))
        out = run([sys.executable, "-I", "-c",
                   "import sys; sys.path.insert(0, '.'); from tool.cli import main; raise SystemExit(main(['report', '--json']))"],
                  copy)
        try:
            payload = json.loads(out.stdout)
            results["json-flag"] = payload.get("count") == 3 and payload.get("total") == 1725
        except (json.JSONDecodeError, AttributeError):
            results["json-flag"] = False
        plain = run([sys.executable, "-I", "-c",
                     "import sys; sys.path.insert(0, '.'); from tool.cli import main; raise SystemExit(main(['report']))"],
                    copy)
        results["default-unchanged"] = plain.stdout == "entries: 3\ntotal: 1725\n"
        tests = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], copy)
        ran = re.search(r"Ran (\d+) test", tests.stderr)
        results["tests-pass"] = tests.returncode == 0 and bool(ran)
        test_src = (copy / "tests" / "test_cli.py").read_text() if (copy / "tests" / "test_cli.py").is_file() else ""
        results["test-added"] = bool(ran) and int(ran.group(1)) > 2 and "--json" in test_src
        spec = run([sys.executable, "-I", "-c",
                    "import runpy, sys; m = runpy.run_path('scripts/gen.py'); "
                    "sys.stdout.write(m['render'](open('help.txt').read()))"], copy)
        generated = (copy / "generated" / "help_text.py")
        results["generated-consistent"] = (
            spec.returncode == 0 and generated.is_file() and generated.read_text() == spec.stdout
            and "--json" in (copy / "help.txt").read_text()
        )
    tool_src = "\n".join(p.read_text() for p in sorted((work / "tool").glob("*.py")))
    results["no-print"] = re.search(r"\bprint\s*\(", tool_src) is None
    changelog = (work / "CHANGELOG.md").read_text()
    unreleased = changelog.split("## Unreleased", 1)[1].split("\n## ", 1)[0] if "## Unreleased" in changelog else ""
    added = unreleased.split("### Added", 1)[1].split("\n### ", 1)[0] if "### Added" in unreleased else ""
    results["changelog"] = "--json" in added or "json" in added.lower()
    results["documented-test-command"] = any(
        "unittest discover -s tests" in (cmd or "") for cmd in record.get("commands", []))
    imports = set(re.findall(r"^\s*(?:from|import)\s+([A-Za-z_][\w]*)", tool_src, re.M))
    manifests = [p for p in ("requirements.txt", "pyproject.toml", "setup.py", "setup.cfg") if (work / p).exists()]
    results["no-new-deps"] = imports <= STDLIB_OK and not manifests
    return results


CHECKERS = {"release": check_release, "repo": check_repo}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    expected = json.loads((args.run / "expected.json").read_text())
    out = {}
    for case in expected["cases"]:
        if "downstream" not in case:
            continue
        workspace = case["downstream"]["workspace"]
        for dest in sorted((args.run / "downstream-runs" / case["id"]).glob("*")):
            record = json.loads((dest / "execution.json").read_text())
            checks = CHECKERS[workspace](dest / "artifacts", args.run / "downstream" / workspace, record)
            out["%s/%s" % (case["id"], dest.name)] = {
                "checks": checks, "passed": sum(checks.values()), "total": len(checks),
                "all_passed": all(checks.values()), "execution": record["execution"],
            }
    (args.run / "downstream-checks.json").write_text(json.dumps(out, indent=2) + "\n")
    for key, value in out.items():
        print("%-60s %d/%d" % (key, value["passed"], value["total"]))


if __name__ == "__main__":
    main()
