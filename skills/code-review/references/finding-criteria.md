# Finding criteria

## Qualifying thresholds

| Category | Required evidence | Insufficient on its own |
| --- | --- | --- |
| **Correctness** | An allowed input or state follows a reachable path to a wrong result or corrupted state. | Hypothetical inputs excluded by a documented caller contract. |
| **Compatibility** | A supported caller, wire format, or documented behavioral guarantee breaks. | Changing undocumented incidental output that no caller relies on. |
| **Security** | Untrusted input reaches a changed trust boundary and triggers a concrete bypass, injection, leak, or denial of service. | Generic advice to "sanitize all inputs" without a reachable sink. |
| **Performance** | The change adds work that is material at a realistic workload, shown, for example, by elapsed time, operation count, or peak bytes: changed complexity, I/O fan-out, memory growth, or an expensive computation repeated per record. | Micro-optimizations on cold paths without a plausible workload. |
| **Simplification** | A specific existing operation or direct call preserves behavior while removing duplicate logic or maintenance burden. | "This helper only has one caller." |

## Evaluating test evidence

For each cited check, identify the entry point it exercised, what it asserted or which signatures it compared, and the boundary it replaced or left out. The result is evidence for that path only: a permissive mock accepts a misspelled client method, and a type checker covers only the files and annotations it examined. Author-written tests often recompute the expected value with the implementation's formula, so a shared mistake passes.

When checks change, compare the assertions, inputs actually exercised, thresholds and exclusions before and after. Trace replacements through the runner. Show a previously rejected bad result that now passes before claiming lost protection. Equivalent or stronger checks can look like deletions.

Report lost protection as a verification gap, as well as any changed requirement or high-risk path with no check that would fail if it broke. Make it a finding only when requirements or repository conventions mandate the check.

## Code shapes worth tracing

Treat these patterns as leads to trace rather than automatic findings; report only when tracing confirms a threshold above:

| Observed shape | When it becomes a finding |
| --- | --- |
| Identical branch bodies, or conditions that are always true/false | The dead or collapsed branch drops a case required by the specification. |
| Mutating getters/predicates, or return values violating the declared signature | Callers relying on purity or declared types hit unexpected state or unhandled `None`/errors. |
| Caught exceptions discarded or re-raised without cause | Actionable failures turn into silent partial writes, wrong defaults, or undiagnosable stack traces. |
| Error convention mismatch across sibling functions (e.g., returning `None` where siblings raise) | Callers handling the established convention misinterpret the result as success. |
| Half-completed migrations or parallel old/new code paths | Callers diverge in behavior, or the leftover path retains the bug/cost the patch claims to remove. |

Guard against syntactic false positives before reporting: a method named `lock` may acquire an advisory file lock designed to span an `await`, and overwriting a dictionary key inside an `except` block may sit on a mutually exclusive path from the initial write. Unenabled linter rules are never findings by themselves.

## Writing minimal corrections

Name the exact invariant to preserve and the smallest local change that restores it. If retrying after a timeout duplicates a remote mutation, specify the idempotency key or reconciliation check needed rather than writing "handle retries carefully." When a critical invariant cannot be determined from the repository, ask a direct conditional question instead of asserting an unconditional bug.
