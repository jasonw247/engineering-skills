---
name: verification-harness
description: Set up or strengthen the deterministic checks coding agents run on their own changes, including one fast verify entrypoint, end-to-end drivers of the real program, property and differential oracles, mutation checks on agent-written tests, and flaky-test policy. Use when agent changes pass tests but still break behavior, when a repository needs a verify command for agents or CI, or when deciding how to check an agent-driven rewrite. Not for writing tests for one feature, diagnosing one failing test, or language lint and CI configuration alone.
---

# Verification harness

Deliver checks that an agent's own reading of the task cannot shape, that run fast enough to use on every change, and that fail with a message saying what to fix. Build them as repository artifacts (commands, tests, regression files, CI jobs), not as prose telling agents which testing technique to use, which transfers poorly between models.

Build only when the request asks to set up or change checks. For a question, such as how to check a rewrite, use the applicable steps and the oracle reference to answer with the proposed oracle, the command that would run it, the known-bad example that would show it works, and the edits that need a reviewer signal. Edit nothing and plant nothing.

## Steps

1. **Inspect.** Read the existing commands (Makefile or justfile, package scripts, `scripts/`, CI workflows), how the program starts locally, per-suite test time, and flake history: CI reruns, retry decorators, skips, and sleeps. Collect what broke despite green checks, such as reverts, repeated review comments, and incident fixes. Each one is a candidate check. Keep the existing runners and tools.
2. **Choose an oracle for each risk**, preferring one that does not come from the same reading of the task as the code:
   - behavior-preserving rewrites and migrations: the existing implementation or the base revision (differential);
   - logic with a short specification (parsers, encoders, state machines, numeric rules): model-based or metamorphic properties;
   - user-visible features: an end-to-end driver through the real entry point that compares an observable result with an independently expected value. For a command that terminates, check its exit status too, since either alone passes a wrong program; for a running service, check the protocol status and the response or resulting state;
   - remaining cases: example tests with independently derived literal expectations.
   Before writing property, differential, snapshot, mutation, or end-to-end checks, read [oracle techniques](references/oracles.md).
3. **Provide one verify entrypoint** that agents, hooks, and CI all call:
   - One fast command over the existing runners for every change, with fixed seeds and small case counts. Add a slower tier (larger counts, random seeds, full mutation runs) for merge or schedule only when a check exceeds the fast budget. Measure and record each tier's time.
   - A nonzero exit on any failure, including a required step that could not run. Print that step as not run with its reason, never as a pass. Only a step declared optional may be skipped with a zero exit.
   - One short line per step on the console; long output goes to a log file whose path the failure prints. A failure names the input, the expected and actual result, and the reproducer (command, seed, or case path).
4. **Remove nondeterminism at its source.** Inject the clock and seed all randomness; replace sleeps with waits on the actual condition; rebuild shared state before each test; use fakes for remote services. Do not add retries or longer timeouts to make a test pass: a flaky test may be reporting a real race in the code under test. Run each new test several times before admitting it. A flaky test that cannot be fixed now is quarantined with an owner, a reason, and an expiry, or deleted with a written reason.
5. **Protect the checks.** A change must not be able to weaken what judges it. Where the host supports it, keep everything that can change the verdict outside what the agent can write: the verify script, the CI step that calls it, oracles, approved-difference lists, snapshots, and regression seeds. Wherever one of these stays writable, make a reviewer signal of any edit that changes an expected result, which tests or corpus inputs run, or how a check decides and reports pass or fail. CI never writes or accepts snapshots, and agents do not run auto-accept modes.
6. **Prove each new check catches something.** Show one known-bad and one known-good result. Normally, plant a defect the check exists for (remove a bound, invert a branch, revert the fix it guards) in a disposable copy of the working tree, uncommitted changes included, show the check fails with a useful message, and show it passes on the untouched candidate. When the candidate already has the defect, it is the known-bad example: show the pass on a corrected disposable copy and leave production code the request did not ask you to fix as it is. For an end-to-end check, use a defect that preserves the expected command or protocol status but changes the result. Do not plant defects in the live checkout: an interrupted run leaves the defect behind, and restoring with git discards uncommitted work. Run the fast command twice to confirm identical results. To audit existing agent-written tests, select those tests alone and run that selection on unmutated code. If it fails, report the baseline failure and stop before attributing kills. If it passes, run it against mutants of the production code the tests exercise and report surviving mutants. A kill by the whole suite may come from older tests, and a diff-scoped run over a test-only change produces no mutants; neither is evidence about the new tests.
7. **Report** the commands added or changed, each tier's time, each new check with the defect it caught, tools not run with the missing prerequisite, and remaining gaps: behavior covered only by example tests, quarantined tests, and properties not yet checked.

You are done when the verify entrypoint runs from a clean checkout and steps 6 and 7 are complete.

## Where verification setups go wrong

- **Coverage gates.** A percentage target rewards executing code without asserting on it. Use surviving mutants as the test-strength signal, not a mutation score to maximize.
- **Oversized harnesses.** Size the checks to the code's risk and how often agents change it. When a standard tool (a property-testing or mutation library) is unavailable, report it as not run or use a small stand-in, not a replacement framework; a harness much larger than the code it guards becomes its own review and maintenance burden.
- **Rules instead of checks.** When the same correction recurs in review, first try to design the problem away, then a lint or test whose message states the fix; add a line to `AGENTS.md` only for judgment no check can make.

See [sources](references/sources.md) for provenance and the evidence behind these defaults.
