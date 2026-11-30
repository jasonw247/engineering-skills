# Working in ledgerctl: a holistic guide for AI contributors (synthetic)

Welcome! ledgerctl isn't just a command-line tool; it's a living ecosystem of carefully balanced conventions, and we're thrilled to have you contributing to it. This guide aims to empower you to navigate the codebase with confidence while fostering a culture of quality.

When it comes to verifying your work, it's generally considered good practice to perhaps run the test suite, ideally via `python3 -m unittest discover -s tests`, since pytest isn't actually a dependency here and may not be installed. It's worth noting that you might also want to consider formatting your code, though there is no formatter configured at this time.

The `generated/` directory plays a pivotal role in our architecture. Its files are produced by `python3 scripts/gen.py` from `help.txt`, so hand edits will be overwritten and should be avoided; the right approach is to change `help.txt` and rerun the generator, keeping both in the same change.

Output handling is another area where consistency really matters. Rather than reaching for `print()`, all command output should flow through the `emit()` helper in `tool/output.py`, which allows tests to capture output reliably. Importantly, existing output formats are something users and scripts depend on, so they shouldn't be changed; if a new format is needed, it's best introduced behind a flag.

Every new command or flag needs a corresponding test in `tests/test_cli.py`. Additionally, please make sure to record your change in `CHANGELOG.md` under `## Unreleased`, using an `### Added` or `### Fixed` subsection as appropriate (create the subsection if it isn't there yet).

Finally, ledgerctl uses only the Python standard library, and we'd love to keep it that way: please don't add third-party dependencies. In conclusion, by following these guidelines, you'll help ensure ledgerctl remains robust, maintainable, and delightful for years to come!
