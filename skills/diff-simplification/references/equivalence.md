# Equivalence risks

Trace the original and proposed paths on the same inputs, including failure and cancellation. Keep the original if you cannot establish equivalence.

- **Values and evaluation.** Truthiness conflates absence with zero, false or empty values. Trimming can erase meaningful whitespace. Check normalization, conversion count and iterator consumption. Inlining a reused value can repeat effects or telemetry. Reordering conditions can change short-circuit errors.
- **Entry points and errors.** A handler's validation may leave jobs, scripts and direct callers uncovered. Compare rejection timing, translated exceptions, causes and messages. A similar helper may order work or report partial failure differently.
- **State and resources.** Follow writes and cleanup through success, exceptions, timeouts and cancellation. Check lock scope across waits and who closes each resource. A one-use wrapper may own that boundary.
- **Retries.** Trace a lost reply after a successful write. Preserve identity, receipt persistence and lookup order so recovery cannot repeat committed effects.
