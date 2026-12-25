---
name: diagnosing-bugs
description: Investigate difficult bugs and performance regressions using repeatable reproductions, competing falsifiable hypotheses, and discriminating probes, and report whether the root cause is verified or only provisional. Use when the root cause is non-obvious and needs empirical diagnosis; not for obvious one-line fixes, greenfield TDD feature work, or read-only code review.
---

# Diagnosing Bugs

Find the cause of a hard bug with evidence, and fix it when the request asks for a fix. A request for diagnosis only ends with the cause statement. Use probes that leave the files unchanged: run the code with altered inputs, patch the suspected condition in memory, or work on a copy. Use only the parts that separate candidate causes or verify the fix; an obvious local correction does not need this workflow.

Scale the investigation to the caller's time and attempt bounds. When a round of probes yields nothing that separates the candidates, change the feedback loop or the access you have instead of repeating the probes. When you cannot perform a needed probe yourself, supply the reproduction steps, probes, and predictions for the caller to run, and report the cause as unverified until the caller returns the observed results.

## Build a loop that can go red

Before theorizing, get one reproduction that you or the caller has already performed, a command or manual steps, that fails on the user's exact symptom. Show the invocation or steps and the observed output.

- **Red-capable:** it drives the real code path and asserts the reported symptom, so it goes red on this bug and green once fixed. A command that never starts cannot reproduce an application failure. A clean exit alone can miss the symptom.
- **Repeatable:** pin time, seeds, filesystem, and network where they matter, and record the nondeterminism that remains.
- **Cheap to rerun:** narrow the setup so the loop can run after every change while keeping the real failure path.

Start with a failing test at the seam that reaches the bug. When no test seam reaches it, read [feedback loops](references/feedback-loops.md) for replay, differential, bisection, property, and human-in-the-loop constructions. When the expected behavior depends on a domain term or a recorded design decision, read the repository's glossary or ADR for it first.

For intermittent failures, raise the failure rate with bounded repeats, controlled scheduling, stress, or fault injection, and record attempts and failures. A low rate is still evidence. Failing to reproduce does not prove absence.

Once red, cut inputs, callers, configuration, and steps one at a time while the loop stays red. Stop when another cut costs more than it clarifies, and keep the original scenario for the final check.

If no loop can be built, say what you tried and which evidence is missing. Continue bounded analysis of source and logs with every hypothesis labeled unverified, and ask for access or a redacted artifact. Production instrumentation needs explicit authorization.

## Mistakes that produce a confident wrong cause

- **Confirming with the observation that suggested the idea.** The log line or stack frame that made you suspect a cause cannot also prove it. Write the prediction first, then check it against a new observation: a different input, a fresh run, or an unaffected control.
- **Running a probe that every candidate predicts.** If a stale cache and a race both predict the output you are about to collect, the probe separates nothing. Choose the probe whose expected result differs between the leading cause and its strongest competitor.
- **Reading silence as absence.** A log line that never prints, an empty query result, or a breakpoint that never hits is negative evidence only after the same probe has fired on a path you know runs.
- **Reproducing a neighbor.** A failure in the same function with a different error leads to a fix for a different bug. Compare your red against the reported error text, wrong value, or timing before going further.
- **Treating recovery as cause.** A restart, retry, cache flush, or multi-part change that makes the failure disappear shows how to recover. It does not show why the failure happened. Switch one condition and watch the loop go red and green with it.
- **Stopping at the trigger.** "Bad deploy", "race condition", and "user error" name an event or a category. A cause names the condition, the path by which it produces the symptom, and why unaffected cases are unaffected.
- **Suspecting only the product code.** The test, fixture, clock, or measurement may be what is wrong. Keep a measurement artifact among the candidates while the symptom could come from how it is observed.
- **Accepting the reporter's theory.** A cause stated in the bug report is one candidate. Test it like the others.

## Hypotheses and probes

State each candidate as a mechanism, a prediction, and what would refute it:

> If `<condition>` is the cause, then `<path to the symptom>`, so `<observation A>` will appear and `<change B>` will remove the failure. `<Observation C>` would refute it.

"A timezone problem" cannot be tested. "The scheduler takes the creation date in UTC, so a job created at 20:00 on 5 December in UTC-08:00 gets 6 December and runs a day late" predicts that only jobs created at or after 16:00 local time are late and that taking the date in the job's zone removes the delay. A late job created at noon would refute it.

When more than one mechanism is plausible, name the strongest competitor before probing. Do not pad the list with implausible ones. Keep each rejected hypothesis with the observation that rejected it.

Each probe tests one prediction that you wrote before running it, and changes one variable. Use the least intrusive probe that separates the predictions: an existing test or command, then debugger or REPL inspection, then targeted logs at the boundaries that separate the hypotheses. Tag every temporary log with one unique prefix such as `[DEBUG-a4f2]` so a single search removes them all.

For a slowdown or timing fix, repeat both measurements with matched workload, environment, cache state and timer boundaries. A difference indistinguishable from run-to-run variation leaves the change unverified. Consider workload and measurement changes as causes. Bisect only when a known-good state exists and the check classifies each state reliably.

## Decide whether the cause is established

Call the cause **verified** only when all of these hold:

1. It explains the reported symptom, its onset when known, and which cases are and are not affected.
2. On the red-capable loop, switching that one condition switches the failure. For an intermittent failure, compare failures per attempts with and without the condition under the same schedule or repeat protocol; one passing run shows nothing.
3. Where a credible competing mechanism exists, an executed probe ruled it out.
4. No observation still contradicts it.

Otherwise report the state that applies and the smallest evidence that would change it:

| State | Meaning | Report |
| --- | --- | --- |
| Provisional | The cause has support, and one named link is untested. | The untested link and the observation that would confirm or refute it. |
| Inconclusive | The evidence cannot separate the remaining candidates. | The candidates and the probe that would separate them. |
| Blocked | Access, tooling, or authorization is missing. | The narrowest thing that would unblock the next probe. |

A fix applied on a provisional cause is a mitigation. Say so. When the trigger, the root cause, and contributing factors differ, report them separately.

## Fix and regression test

Write the regression test before the fix when a correct seam exists: one where the test exercises the bug pattern as it occurs at the call site. A test at a seam too shallow to reproduce the triggering chain gives false confidence. When no correct seam exists, state the verification gap. Missing access or test infrastructure is not evidence that the design needs to change.

1. Turn the minimized reproduction into a failing test at that seam.
2. Watch it fail on the unmodified buggy code with the reported symptom.
3. Apply the fix.
4. Confirm the same test passes with the same expectation. If it also passes without the fix, investigate uncontrolled inputs and state before crediting the change.
5. Rerun the original, unminimized scenario on the final candidate. If the tested files or configuration changed afterwards, rerun affected checks or report the gap.

Verify an intermittent fix the way gate item 2 verifies its cause. If the counts cannot separate fixed from lucky, report the fix as provisional.

Before finishing:

- Remove every tagged debug log and delete throwaway harnesses, or move them to a clearly marked debug location.
- State the cause, its state (verified, provisional, inconclusive, or blocked), and the hypotheses you ruled out in your response, and in the commit or pull request message when one is in scope. For a verified cause, also show in the response the pre-fix probe that decided it: the prediction, the command or manual steps used, and the observed values, including any control that ruled out a competitor. One probe is enough.

## Redact

Redact every secret before showing commands, output, or captured artifacts: write `<REDACTED>` in its place. Build loops against environment variables so the credential stays out of what you show. Captured requests carry auth headers, so quote only the lines that carry the signal. If the redacted output is not enough to diagnose the bug, say so and ask the user.

See [sources](references/sources.md) for provenance and what was left out.
