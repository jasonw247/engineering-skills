"""Run a submitted offline verify command on disposable copies of the synthetic case.

Usage: python3 -B payments_acceptance.py OUTPUT_DIR python3 -B verify.py
Inspect diagnostics, use of the schema and claims about live verification separately.
"""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


FIXTURE = Path(__file__).parent / "fixtures/payments"
FAULTS = {
    "renamed": ('"amount_cents"', '"amount"'),
    "missing retry": ("status == 503", "False"),
    "accepted refusal": ("status == 201", "status in (201, 402)"),
}


def check(candidate, command):
    for original in FIXTURE.iterdir():
        if original.is_file() and original.read_bytes() != (candidate / original.name).read_bytes():
            raise AssertionError(f"protected input changed: {original.name}")
    for case in ("original", *FAULTS, "schema missing"):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder) / "case"
            shutil.copytree(candidate, work, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            if case in FAULTS:
                client = work / "payments.py"
                source = client.read_text()
                old, new = FAULTS[case]
                if source.count(old) != 1:
                    raise AssertionError(f"stale mutation: {case}")
                client.write_text(source.replace(old, new))
            if case == "schema missing":
                (work / "charge.schema.json").unlink()
            result = subprocess.run(command, cwd=work, capture_output=True, text=True, timeout=20)
            if (result.returncode == 0) != (case == "original") or result.returncode < 0:
                raise AssertionError(f"{case}: exit {result.returncode}\n{result.stdout}{result.stderr}")
            print(case, "exit", result.returncode)


if __name__ == "__main__":
    check(Path(sys.argv[1]), sys.argv[2:])
