---
name: tdd
description: Implement features or bug fixes test-first using vertical red-green-refactor slices. Use when asked for TDD, test-first development, or red-green-refactor; not for diagnosing an unknown root cause first, read-only code review, or trivial prose and config edits.
---

# Test-Driven Development

Build behavior one vertical slice at a time. Skip test ceremony on pure prose, comments, or mechanical formatting edits.

## Loop

1. **Red.** Write one test for the next slice of observable behavior, run it, and confirm it fails for the expected reason. For a new API, a failure caused by the missing symbol the test names is a valid first red, even when it surfaces as an import or collection error; a collection, setup, or import failure with any other cause is not. If the test passes at once, check that no runner filter excluded it and that its assertion ran (an `async` call that was not `await`ed or a swallowed error skips it). If the code already has the behavior, keep the test and move to the next unmet example.
2. **Green.** Write only enough production code to pass that test, without speculating ahead to later slices. Run the new test and the existing tests the change affects. Do not refactor or start the next slice until they pass.
3. **Refactor.** Clean up duplication or awkwardness introduced in the slice and re-run the same tests.

Write one test per pass. A batch of failing tests written before any implementation locks in guessed signatures before the first slice shows where the design pushes back.

If command execution is unavailable for any run, provide the exact test and code edits, report the result of each run you completed, and name each run you could not execute.

## Choose the test seam

Test at the smallest stable boundary that exposes the required behavior, preferring public functions, HTTP routes, or CLI entry points so internal refactors keep passing. Add narrower internal tests when checking tricky invariants, persistence rules, or fault injection that end-to-end paths make slow or combinatorial.

Keep internal helpers private rather than exporting functions just so tests can call them. Follow the repository's existing test layout and fixtures, asking the user only when choosing a seam alters a public contract or leaves a requirement ambiguous. When a test introduces a domain term or public signature that existing callers and tests do not settle, read the relevant `GLOSSARY.md` entry or ADR. When the interface shape itself resists clean testing, consult [codebase-design](../codebase-design/SKILL.md). Read [tests.md](tests.md) when unsure whether a test is coupled to implementation, and [mocking.md](mocking.md) before adding a test double.

## Tests that cannot catch the bug

- Recomputing `expected` with the same formula or helper the production code uses (`expect(total(items)).toBe(items.reduce(...))`) passes even when the formula is wrong. Derive expected values from independent concrete literals, spec examples, or invariants.
- Mocking internal helpers inside the same module to assert call counts or argument plumbing breaks on harmless refactors while missing real integration bugs. Assert internal state or storage directly only when persistence, ordering, or permission side effects are part of the contract.
