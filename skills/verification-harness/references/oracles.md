# Oracle techniques

Read the section for the check being added. Tool flags change between releases; confirm them against the installed version's documentation before relying on them.

## Failure paths and saved results

- **Distinguish the intended failure from setup errors.** For cleanup after a failed operation, call one helper inside the exception assertion. Have it write and read back a canary, then raise a dedicated exception inside the managed scope. Assert the canary is gone after unwinding. In a disposable copy, make the write fail early with an ordinary error. A check that still passes never proved cleanup after a successful write.
- **Follow a value to the decision it drives.** When a producer and reader pass separately, exercise the real save and reload path. Use a known nonzero value that changes the decision, a genuine zero and an absent value. Remove the field from the writer in a disposable copy and show that the nonzero case fails. Check the contract for missing data before treating absence as zero.

## Property tests

- **Choose properties by how independent they are of the code.** When the repository's contract states a property, test that one. Otherwise prefer a model-based property (compare against a simple reference such as a sorted list or map), then a metamorphic one (how output changes when input changes in a known way), over postconditions and bare invariants. Use metamorphic properties when a reference model would repeat the implementation's logic. Round trips (`decode(encode(x)) == x`) and idempotence suit encoders and normalizers.
- **Test only what the code claims.** Take properties from documentation, types, and callers. An invented property produces false failures, and a property that restates the implementation cannot fail.
- **Exercise refusals where valid actions succeed.** A closed order can reject every payment and hide a broken amount check. Try the contract's invalid values in an open order, including fractions just beside valid integers and values beyond each limit. Assert the specified exception, response or no-op and check for unintended writes.
- **Check each transition.** Drive real actions in sequence. Compare every promised field, including status changes and values that must survive. Report the states, inputs and bounds covered. Reserve exhaustive claims for the enumerated model. A cutoff can leave eventual progress undecided.
- **Generate valid inputs for success paths instead of filtering.** Build values from their constructors or constrained strategies. An early `return` or a swallowed exception inside the test passes without asserting; heavy `assume()` or `prop_assume!` filtering hides the region where bugs live. Treat Hypothesis `filter_too_much` health checks and proptest reject-limit failures as generator bugs, not settings to raise.
- **Persist failures.** proptest names the regression file it wrote in the failure output; commit that file. By default it is under `proptest-regressions/` beside the source directory, or next to the test's source file when proptest finds no `lib.rs` or `main.rs` above it. In Hypothesis, copy each shrunk failure into a permanent `@example(...)`; `@reproduce_failure` is temporary and errors on a different Hypothesis version. fast-check prints `{ seed, path }`; pass them to `fc.assert` to replay.
- **Keep the fast tier deterministic.** Hypothesis activates its `ci` profile when the `CI` environment variable is set (`derandomize=True`, `deadline=None`, `database=None`, `print_blob=True`). proptest reads `PROPTEST_RNG_SEED` and `PROPTEST_CASES`; its default is 256 cases. Use small fixed-seed runs in the fast command, and larger random-seed runs only in a slower tier that step 3 justifies. Set proptest `timeout` (needs the `timeout` feature) and `max_shrink_time` (needs `std`), since both are unlimited by default.
- **Check that a failure fails for the right reason.** Before reporting a property failure as a bug, confirm it reproduces, uses an input covered by the contract (including specified refusals), and violates a property the code claims.

## Differential tests

- **Pick a trusted oracle.** Use the old implementation for a rewrite or migration, a reference library or second implementation for standard formats, or the base revision for a refactor that must not change behavior. To run the base revision, build it in a separate worktree at the merge base and call both through the same interface.
- **Generate only inputs with defined behavior.** Inputs whose result is unspecified make every mismatch ambiguous.
- **Feed both generated inputs and a corpus** of real or representative inputs. Report the first differing input in minimized form.
- **Separate comparison, cleanup, and accepted differences.** Compare on the fields that matter; normalize nondeterministic values (timestamps, IDs, ordering where order is unspecified) before comparing; record accepted mismatches in a reviewed file with one reason per entry rather than inside the comparison code. Remove entries when their cause is gone; an unpruned list turns into "accept everything".
- **Assert an intended change; do not ignore it.** When the new code must differ in a stated way, compare its output with the oracle's output transformed by that change, for example `new(x) == old(x).rstrip("-")`. Normalizing both sides or allow-listing the mismatch passes a rewrite that never made the change. Include an input where the change applies.

## Snapshot and golden tests

- **Normalize before snapshotting.** Redact or match volatile fields (Jest property matchers, insta redactions) and freeze clocks.
- **CI never writes snapshots.** A regenerated snapshot accepted after a failure records the bug as the expected output. Jest does not write new snapshots under `--ci`; insta's default `INSTA_UPDATE=auto` does not write in CI. Run `cargo insta test --unreferenced=reject` to catch orphaned snapshots. Agents do not use `INSTA_UPDATE=always`, `--force-update-snapshots`, or `jest -u`.
- **Keep snapshots small and named for the behavior**, so a reviewer can judge a change at a glance.

## Mutation testing

- **For a production-code change, mutate only the diff in the per-change run.** A run is diff-scoped only when its mutants are selected from the change: `cargo mutants --in-diff change.diff` takes a diff file (for example from `git diff <base>`) and matches only code under test, so a test-only diff produces no mutants. To audit tests, target the production code they exercise, as step 6 of the skill says. Stryker `--incremental`, PIT `withHistory` (documented as experimental), and mutmut reruns instead reuse a stored run and skip mutants whose code and tests are unchanged; Stryker misses changes outside mutated and test files (environment, snapshots). With those tools, name what to mutate (Stryker `--mutate`, `mutmut run "module.function*"`) to keep a per-change run inside its budget.
- **Cap and filter what is shown.** Surface at most one mutant per changed line and skip code whose mutants reviewers do not act on.
- **Report timeouts and failed launches separately.** Even if the tool counts them as kills, they cannot demonstrate that an assertion noticed the defect.
- **Report survivors as specific gaps** ("no test notices when the cap is removed"), not as a score to raise. Mark equivalent mutants with the tool's skip mechanism and a reason.
- **Admit generated tests through filters.** A generated test is kept only if it builds, passes on several consecutive runs, and kills a mutant or covers behavior no existing test does.

## End-to-end drivers

- **Drive the real entry point and judge its result as step 2 of the skill says**: a CLI transcript runner, an HTTP or RPC harness against a locally started service, browser automation (Playwright or the Chrome DevTools Protocol), or a device simulator, each checked against an expected output, response, or page state that was reviewed or derived independently of the code. Unit tests and ad hoc requests miss integration failures that an agent then reports as done.
- **On a project built over many agent sessions, keep a feature list** naming each user-visible feature and its end-to-end check, in a structured file the agent may update only by running checks.
- **Record the driver's blind spots** (for example, native dialogs that browser automation cannot see) next to the check, so a pass is not read as covering them.
- **Keep driver output compact.** Print one line per feature, write traces, screenshots, and logs to files, and print the path to the evidence on failure.
