---
name: python-project-setup
description: Initialize, repair, or modernize Python packaging, dependency groups, lockfiles, and local/CI checks (`pyproject.toml`, `uv`, Poetry, Hatch, setuptools, Ruff, type checkers, pytest). Use when creating a Python package, fixing broken imports or wheel contents, or setting up project checks; not for routine Python code edits or unrequested tool migrations.
---

# Python project setup

Deliver an installable Python project whose package discovery, dependencies, and checks match its workload, verified from the built wheel. For a plan or assessment, stop after step 1 and report findings and the checks you would run; change nothing.

## Steps

1. **Inspect.** Read the packaging files (`pyproject.toml`, `setup.py`/`setup.cfg`, lockfiles, `requirements*.txt`, `.python-version`), CI workflows, and installed tool versions (`python3 -V`, `uv -V`, `pip -V`). Keep existing package managers, build backends, linters, type checkers, directory layout, and `requires-python` unless migrating them is the task. For C/CUDA extensions, conflicting training vs serving pins, or multi-package workspaces, read [workload choices](references/workload-choices.md).
2. **Configure** only what was asked: lint and test setup needs no distribution, and a small library needs no framework, settings library, `domain/`/`adapters/` tree, or coverage gate.
   - For a new project with no tool specified, use `pyproject.toml`, a `src/<package_name>/` layout with `__init__.py`, `ruff` (`check` and `format`), `mypy`, and `pytest`. Offline, configure only installed tools and report the ones left out.
   - Add `[build-system]` whenever the project builds a wheel, exposes `[project.scripts]`, or is imported as a package, with a backend version floor only for a feature the project uses. With `uv` and pure Python, use `uv_build`: `uv build` runs it from the uv binary without a download when `requires` admits the installed uv version. A compiled extension needs a backend that builds it. Without `uv`, follow [without uv](references/without-uv.md).
   - Runtime dependencies are the `dependencies` array inside `[project]` (`dependencies = ["httpx>=0.27"]`; `[project.dependencies]` is not a valid table), extras go in `[project.optional-dependencies]`, and developer tools in `[dependency-groups]` (PEP 735).
   - Regenerate a lockfile with the manager's resolver. A `requirements*.txt` is a lock output only when the repository generates it (a `pip-compile` or `uv pip compile` header, or a CI step that writes it); otherwise leave its ranges alone.
3. **Verify the built wheel** when the task delivers or repairs a distribution. `uv sync`, `poetry install`, and `pip install -e .` install the project editable, so its import succeeds from any directory even when the wheel is missing files. Build the wheel and list its entries (`python3 -m zipfile -l dist/*.whl`). Unless the request covers environment setup or installed-wheel verification, or the user approves, leave the installed-wheel check pending and go to step 4. Otherwise install the wheel file into a new throwaway environment (`uv venv <new dir>`, which without a path targets the project's `.venv`; `python3 -m venv <new dir>` without uv). From outside the checkout, import the public module and each extension module the build configuration declares (one the build dropped is missing from the listing too; for a setuptools `Extension(optional=True)` that was not built, exercise the fallback instead), and run each CLI entry point (`--help` and one failing invocation's exit code). Offline, pass `--offline` to uv; with pip, follow [without uv](references/without-uv.md). If the wheel cannot be built, report which weaker check ran.
4. **Run the configured checks and report** changed files, commands and results, and each check skipped for a missing tool or package index.

## Packaging traps local runs miss

- `python -m pytest` prepends the current directory to `sys.path`, even with `--import-mode=importlib`, so flat-layout tests import the source folder while a broken wheel goes unnoticed. Use `src/<package_name>/` and run the environment's `pytest` console script against the installed package.
- `setuptools` flat-layout auto-discovery skips root names such as `tests`, `docs`, and `scripts` but takes `notebooks/`, `migrations/`, or `configs/` for a package. Beside the real package the build fails with `Multiple top-level packages discovered`; beside a single-module `acme.py` it succeeds and ships the directory without the module. Use `src/<package_name>/`, or set `[tool.setuptools.packages.find]` with `include = ["<package_name>", "<package_name>.*"]` (`"<package_name>*"` also matches a sibling such as `<package_name>_private`), or name the single module with `[tool.setuptools] py-modules = ["acme"]`.
- Downstream type checkers ignore a library's inline annotations unless an empty `py.typed` ships inside the package directory (PEP 561). Data files (`.sql`, `.json`, templates) drop out of wheels unless the backend's VCS or package-data rules cover them; confirm in the wheel listing.
- `setuptools>=77`, `hatchling>=1.27`, and `uv_build` accept PEP 639 SPDX strings (`license = "MIT"`, `license-files = ["LICENSE*"]`). When adopting one, delete the `License ::` trove classifiers and any `{ text = "..." }` table; not every backend rejects the mix, so a clean build does not show they are gone.
- A clean lint at the minimum version does not prove the floor: Ruff's `UP` rules at `py39` pass `from typing import Self`, which fails at import on 3.9. Run step 3 with the lowest supported interpreter (`uv venv --python 3.x <new dir>`), or report that the floor was not exercised.

[Sources](references/sources.md) give provenance and the packaging specifications.
