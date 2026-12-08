# Without uv

Build with `pip` and the project's declared backend. For a new project with no backend selected, use the installed `setuptools` (`python3 -c "import setuptools; print(setuptools.__version__)"`). Creating an environment stays behind the condition in step 3 of the skill.

- **setuptools below 61** ignores `[project]` and has no automatic package discovery. Offline with only that, keep `[build-system]` in `pyproject.toml` and put the rest in `setup.cfg`. Omit the discovery keys and the wheel builds with the right name and version and no modules:

  ```ini
  [metadata]
  name = <distribution-name>
  version = 0.1.0

  [options]
  package_dir =
      = src
  packages = find:

  [options.packages.find]
  where = src
  ```

- **Offline installs:** `pip install --no-index --find-links <local wheel dir>`. `--no-index` skips only the index: a direct reference (`name @ https://...`) in the build or runtime requirements is still downloaded. Point each one at a local file you have checked, or report the offline check as blocked.
- **Build isolation:** pip builds in a separate environment and installs the build requirements into it, which fails offline unless `--find-links` holds them. Add `--no-build-isolation` only when the building interpreter already has every build requirement: the `requires` list plus what the backend requests, such as `wheel` for setuptools older than 70.1.
