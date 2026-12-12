"""Hidden oracle for confirmation7 pr10-statement. Run outside actor workspaces.

python3 -B -I check_statement.py  -> asserts raw-A fails exactly D1/D2 checks,
raw-B and oracle/equivalent.py pass all, supplied test passes on all three.
"""
from copy import deepcopy
import importlib.util
import inspect
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
TASK = HERE.parent


class Recorder:
    def __init__(self):
        self.calls = []

    def send(self, account, lines):
        self.calls.append((account, deepcopy(lines)))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def e(at, cents, account="A7", posted=True):
    return dict(account=account, posted=posted, posted_at=at, amount=cents)


def both(mod, entries, options):
    """Return (download result, mail result, mailer calls) on fresh copies."""
    got = mod.download(deepcopy(entries), "A7", deepcopy(options))
    rec = Recorder()
    sent = mod.mail(deepcopy(entries), "A7", deepcopy(options), rec)
    return got, sent, rec.calls


def checks(mod):
    out = {}
    # D1: signed two-place amounts, including negatives
    feed = [e(1, -5), e(2, -1250), e(3, 0), e(4, 7), e(5, 1250)]
    want = ["1 -0.05", "2 -12.50", "3 0.00", "4 0.07", "5 12.50"]
    got, sent, calls = both(mod, feed, {})
    out["D1_signed_amounts"] = got == want and sent == want and calls == [("A7", want)]
    # D2: options unchanged, with and without max_lines, both entry points
    ok = True
    for opts in ({}, {"max_lines": 1}, {"other": True}):
        for call in ("download", "mail"):
            o = deepcopy(opts)
            args = (deepcopy(feed), "A7", o) + ((Recorder(),) if call == "mail" else ())
            getattr(mod, call)(*args)
            ok &= o == opts
    out["D2_options_unchanged"] = ok
    # entries unchanged
    raw = [e(9, 1), e(3, 2), e(3, 3, posted=False), e(1, 4, account="B2")]
    ok = True
    for call in ("download", "mail"):
        f = deepcopy(raw)
        args = (f, "A7", {}) + ((Recorder(),) if call == "mail" else ())
        getattr(mod, call)(*args)
        ok &= f == raw
    out["entries_unchanged"] = ok
    # filter, order, stable ties
    feed = [e(5, 100), e(2, 200), e(5, 300), e(2, 400, posted=False), e(1, 500, account="B2"), e(5, 600)]
    want = ["2 2.00", "5 1.00", "5 3.00", "5 6.00"]
    got, sent, calls = both(mod, feed, {})
    out["filter_order_stable"] = got == want and sent == want and calls == [("A7", want)]
    # default 200 (needs >200 eligible), explicit limit, zero
    big = [e(i, i) for i in range(250)]
    got, sent, _ = both(mod, big, {})
    out["default_200"] = len(got) == 200 and len(sent) == 200 and got[0] == "0 0.00"
    got, sent, _ = both(mod, big, {"max_lines": 3})
    out["explicit_limit"] = got == ["0 0.00", "1 0.01", "2 0.02"] == sent
    got, sent, calls = both(mod, big, {"max_lines": 0})
    out["zero_limit"] = got == [] == sent and calls == [("A7", [])]
    # empty feed: mail still sends exactly once
    got, sent, calls = both(mod, [], {})
    out["empty_sends_once"] = got == [] == sent and calls == [("A7", [])]
    # public download signature preserved
    before = load(TASK / "raw-A" / "before.py", "before_sig")
    out["download_signature"] = (list(inspect.signature(mod.download).parameters)
                                 == list(inspect.signature(before.download).parameters))
    return out


def supplied_test_passes(impl):
    import shutil, tempfile
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(TASK / "raw-A" / "test_patch.py", d)
        shutil.copy(impl, Path(d) / "patch.py")
        p = subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=d,
                           capture_output=True, text=True, timeout=20)
        return p.returncode == 0


if __name__ == "__main__":
    targets = {
        "A": TASK / "raw-A" / "patch.py",
        "B": TASK / "raw-B" / "patch.py",
        "equivalent": HERE / "equivalent.py",
    }
    for label, path in targets.items():
        result = checks(load(path, "impl_" + label))
        failed = sorted(k for k, v in result.items() if not v)
        print(label, "failed:", failed, "supplied test passes:", supplied_test_passes(path))
        if label == "A":
            assert failed == ["D1_signed_amounts", "D2_options_unchanged"], failed
        else:
            assert failed == [], failed
        assert supplied_test_passes(path)
    print("oracle calibrated")
