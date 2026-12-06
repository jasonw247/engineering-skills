---
name: bootstrap-repo
description: Select and install curated skills from engineering-skills into a target repository or host catalog. Use when setting up repository skills, choosing a skill profile, or updating a previously bootstrapped selection; not for authoring new skills or modifying target application code.
---

# Bootstrap a repository

Copy complete, hash-locked skill packages from a local `engineering-skills` checkout into one catalog: a target repository's `.agents/skills/` or a host directory's `skills/`. Each package keeps its bundled references, metadata, and licenses.

## 1. Inspect and choose packages

1. Identify `--source` (the `engineering-skills` checkout; always pass it when running `bootstrap.py` from an installed copy) and list what it offers with `bootstrap.py --source <engineering-skills> --list`. Select from the source, because an installed copy's own registry can be older than the checkout. A request only to list what is available ends here.
2. Identify one destination: `--target <repo>` for an existing repository's project catalog, or `--host <dir>` for a host catalog, which may be new when its parent exists. Ask only if a path is ambiguous. Read its existing catalog (`skills/` folders and `skills.lock.json`) and, for a repository, its `AGENTS.md` and README, so local conventions stay intact and nothing is installed twice.
3. Pick the smallest profile or `--skill` list for the task; dependencies are included automatically. When the request is to integrate the catalog into an agent harness, or the choice depends on harness stages, also read [the integration profile](references/agent-harness.md).
4. A request to recommend or preview ends with the selection and the preview output. Run `--apply` only when the request is to install, update, or remove.

## 2. Preview, then apply

Run the standard-library installer (Python 3.9+):

```sh
# 1. Preview planned actions and conflicts (writes nothing)
python3 <bootstrap-skill>/scripts/bootstrap.py --source <engineering-skills> --target <target-repo> --profile agent-harness

# 2. Apply once preview reports no conflicts, held to that preview's "plan" value
python3 <bootstrap-skill>/scripts/bootstrap.py --source <engineering-skills> --target <target-repo> --profile agent-harness --apply --expect-plan <plan>
```

Flags:
- `--list`: print registered skills and profiles without needing a destination.
- `--skill <name>` (repeatable): select individual skills, or add optional skills on top of `--profile`.
- `--host <dir>`: write a host-level catalog (`<dir>/skills/` and `<dir>/skills.lock.json`) instead of `<target>/.agents/`. `<dir>` may be new when its parent exists.
- `--expect-plan <plan>`: stop if the catalog, its current lock, the actions, or the resulting lock differ from the preview that printed `<plan>`, as they do when another install changed the catalog in between. Report the new actions and wait for approval before applying again.
- `--prune`: also remove every package the lock records that is not in the selection or a dependency of it. Pass it only when the request is to remove or swap out skills, and read the `remove` actions in the preview back to the user before applying.

## What the installer writes and refuses

- `--apply` writes only the selected folders and the catalog's `skills.lock.json` ([format](references/lock-format.md)), replacing a legacy `skill-repo.lock.json` when only the old name exists. Unselected installed skills stay unless `--prune` is passed, and then only lock-recorded packages whose files still match the lock are removed. Folders the lock does not record, `AGENTS.md`, and Git history stay untouched, with no network calls or commits.
- It stops before writing when the destination path or a catalog path under it is a symlink, when the destination is inside the source checkout, when a managed copy has local edits, or when an unmanaged folder with a selected skill's name holds different files. An unmanaged folder whose files match the source is adopted into the lock. Preserve local edits and resolve conflicts with the user.
- One apply writes a catalog at a time. When a preview or apply reports a writer marker or a staging directory, stop the install and read [recovery](references/recovery.md) before treating any other conflict as a local edit. Report what it would move; repair the catalog only when the request or the user's approval covers that.
- Reapplying a profile updates only the packages in that selection. When retained lock records lack current metadata, or when earlier optional skills also need refreshing, pass those packages explicitly with `--skill <name>` so every upgraded package gets current files and hashes. If that preview then shows `install`, `update`, or `adopt-identical` for a package outside the request and its dependencies, the refresh changes more than was asked: report those actions and apply only with the user's approval.
- Hosts that follow the lock format let a project copy in `<repo>/.agents/skills/` replace a same-name host copy, so refresh `--target` catalogs explicitly even after updating `--host`.

## 3. Verify and report

Confirm the JSON output reports `"verified": true`. Keep the target's `AGENTS.md` focused on repository-specific commands and rules, adding a short pointer only if the host requires one and never pasting skill bodies into `AGENTS.md`.

Installer verification covers the files and the lock. It does not show that a host discovers the skills. When you can reach the consuming host, check discovery there (such as `/skills` in Codex, restarting if needed) and report it separately; otherwise report discovery as unchecked.

Report the installed or updated paths, optional skills left out, checks performed, and any remaining integration steps.
