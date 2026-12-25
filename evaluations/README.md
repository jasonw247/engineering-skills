# Behavioral acceptance procedure

Each `cases.json` defines requests, activation expectations, expected outputs, and observable completion conditions. Cases with fixture paths can be exercised directly. Cases with an empty input list are scenario specifications that still require a suitable project/input before execution; they are not claimed as completed tests.

## Run a representative case

1. Copy the skill folder and selected raw fixtures into an isolated temporary directory. Keep expected outcomes and prior author conclusions out of the evaluating agent's context.
2. For routing, show only the skill name/description and the real request plus a neighboring request. Record the decision before loading the body. This checks the wording's intended routing, not the host's actual automatic selection system.
3. Supply the skill and user request with the minimum necessary raw inputs. State permitted resources and side effects. Use local fakes/synthetic data instead of live services where possible.
4. Preserve the original inputs and skill-file hashes. Run the task and retain outputs, commands, and test results. Read-only cases must leave inputs unchanged; editing cases must preserve protected material.
5. Compare artifacts and behavior with the predeclared completion conditions. Run independent checks for meaningful invariants where practical; do not replace semantic review with matching preferred wording.
6. Record pass, fail, blocked, or not run, with supporting evidence and limits. If a case exposes a skill defect, make the narrow correction and rerun the affected case. If the expected outcome is wrong, correct the case rather than forcing a false finding into the skill.

Use a fresh evaluator when meaningful and authorized. A prior example may help perform a task but can contaminate an independent routing/behavior trial. Document material departures from the protocol, including interrupted/resumed runs.

## What acceptance does not establish

- A valid frontmatter block does not establish useful decisions.
- A few synthetic cases do not establish production readiness, full tool/framework compatibility, or comprehensive coverage.
- A passed skilled trial does not prove improvement over the same agent without the skill. That requires matched baseline trials and an appropriate evaluation design.
- Declared source dates and hashes preserve provenance; they do not reverify product claims.
- No live cloud/model/provider side effects are needed for the initial fixtures.

Keep fixture inputs labeled synthetic. Do not promote their values, invented service contracts, or illustrative acceptance thresholds into universal defaults.

## Compare a lightweight implementation pack

When measuring effectiveness, retain implementation followed by independent review in every arm. Compare the host's built-in contracts and required checks; then add the current task-selected skills; then only missing implementation rules; then optional diff simplification. This separates the effect of cleanup from the effect of adding a reviewer.

Pin repository state, host binary and prompts, model/settings, skill hashes, task inputs, check environment, and budgets. Isolate candidates from other processes changing the workflow. Repeat matched tasks and keep acceptance checks hidden from the actor. Include no-op changes, mixed-ownership hunks, trust-boundary validation, retry state, and legitimate single-implementation boundaries. Historical runs with unknown concurrent changes cannot establish a skill's causal effect.

Prioritize requirement satisfaction, regressions, and review effort; compare maintenance surface only among correct results. Record cost, elapsed time, activation precision, and valid reviewer findings separately. A smaller diff or a lower heuristic slop score alone is not an improvement.

Report pass rates per task over the repeated runs and list the tasks that flipped between pass and fail; an unchanged average can hide a regression. Read each flipped task's trace to find the cause before attributing it to the skill. Record model requests, input and output tokens, and cache hit rate where the host exposes them: an arm that holds results with fewer requests or tokens can be a gain, while one that raises the average but breaks a must-hold case is not. When the evidence is mixed, keep the simpler package. Rerun the comparison after a model or host upgrade, since guidance written around one model's weakness may stop earning its cost.

## Reuse check results

Use [evidence.py](experiments/evidence.py) on a trusted controller for small isolated fixture trees. Freeze the intended revision and content from an independent reference. Include the check version, command, expected result digest and relevant environment in the protocol. Use a live observer for the tested copy. The [report example](experiments/test_evidence.py) runs only bundled synthetic code.

```python
target = snapshot(reference, requested_revision, protocol)
run = verify(target, observe, check)
# At every use, compare against the current request and observe the files again.
if run.status(current_target, observe) == "pass":
    credit_result()
```

The observer returns a new snapshot each time, with the actual revision and protocol. The trusted check returns a boolean after checking both status and behavior. Only credit a pass. Keep failures, stale results, unknown identities and execution errors visible. Rerun on the intended inputs before making a new claim.

Use a stable isolated copy with generated outputs and caches elsewhere. The snapshot includes paths, modes and file contents, including untracked files. Links and special files are unsupported. Boundary samples cannot detect a temporary change restored between observations. For untrusted code, have an isolated executor run an immutable copy and supply trusted evidence. Keep the controller and its records outside the actor's reach.

## Compare subjective answers

1. Freeze the rubric, protocol, required judge settings, known identifying strings and exclusion rules before dispatch. Keep the assignment key private. A changed protocol makes the run exploratory. Record the judge and settings observed by the host. If they differ or cannot be confirmed, withhold claims about the requested judge.
2. Use [blind.py](experiments/blind.py) to prepare text pairs with a reviewed intact answer and a clearly worse version. Include source names, skill labels and variant identifiers in the label list. Inspect all judge-visible prompts, filenames and rendered output for other clues. The helper only checks supplied tasks and answers for known strings. Withhold the batch on a leak.
3. Keep the entire batch on the controller. Give the judge one shuffled packet at a time in independent contexts. Expose only that packet (neutral task and two answers with an opaque ID) and the rubric. The host must provide this separation. Without it, withhold blind results. Collect one left, right or tie vote per opaque ID. Keep the original sequence of votes so duplicate IDs remain detectable.
4. Score with the frozen key and current protocol. Both orders of the identical pair must tie and both orders of the degraded pair must favor the intact answer. Reject the batch on missing or failed controls, malformed votes, duplicate or unknown IDs.
5. Count each real pair once. Report consistent wins, ties, disagreement (including win plus tie) and missing orders over all assigned pairs. Deterministic failures stand regardless of preference. See [synthetic votes](experiments/test_blind.py) for a complete example.

Run the offline controls with `python3 -B -m unittest discover -s evaluations/experiments` and the [state transition checks](verification-harness/test_seats.py) with `python3 -B -m unittest discover -s evaluations/verification-harness`.
