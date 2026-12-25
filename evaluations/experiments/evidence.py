"""Controller-side checks for small, isolated fixture trees. No Git or cache writes."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import stat
from typing import Optional


@dataclass(frozen=True)
class Identity:
    revision: str
    protocol: str
    tree: str


def snapshot(root: Path, revision: str, protocol: str) -> Optional[Identity]:
    """Include every entry, even untracked files. Fail closed on unsupported inputs."""
    if not all(isinstance(s, str) and s.strip() for s in (revision, protocol)):
        return None
    entries = []

    def visit(path):
        mode = path.lstat().st_mode
        if stat.S_ISDIR(mode):
            digest = None
            for child in sorted(path.iterdir(), key=lambda p: p.name):
                visit(child)
        elif stat.S_ISREG(mode):
            digest = sha256(path.read_bytes()).hexdigest()
        else:
            raise ValueError("unsupported fixture entry")
        entries.append((path.relative_to(root).as_posix(), mode, digest))

    try:
        if not stat.S_ISDIR(root.lstat().st_mode):
            return None
        visit(root)
    except (OSError, ValueError, RecursionError):
        return None
    if not any(digest for _, _, digest in entries):
        return None
    tree = sha256(json.dumps(entries, ensure_ascii=True).encode("ascii")).hexdigest()
    return Identity(revision, protocol, tree)


@dataclass(frozen=True)
class Evidence:
    tested: Optional[Identity]
    result: str

    def status(self, requested, observe):
        """Reobserve at the point of credit, even after a successful check."""
        current = observe()
        if not all(isinstance(item, Identity) for item in (requested, current, self.tested)):
            return "unknown"
        if self.tested != requested or current != requested:
            return "stale"
        return self.result


def verify(requested, observe, check):
    """The controller supplies an independent target, live observer and trusted check."""
    before = observe()
    if not isinstance(requested, Identity) or not isinstance(before, Identity):
        return Evidence(before, "unknown")
    if before != requested:
        return Evidence(before, "stale")
    result = check()
    after = observe()
    if not isinstance(after, Identity) or type(result) is not bool:
        return Evidence(before, "unknown")
    if after != before:
        return Evidence(before, "stale")
    return Evidence(before, "pass" if result else "fail")
