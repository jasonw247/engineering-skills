# Three additional effectiveness rounds

The user authorized rounds 6–8 after the original five-round limit. All three completed through Astra 6.3 (Codex CLI, high effort) and independent Claude Opus 5.5 (Claude CLI, high effort). The [review ledger](review-loop.json) records exact source commits, individual scores, findings, dispositions and the stop condition. The historical five-round record is unchanged.

Final ratings: astra: quality 10/10, effectiveness 6/10, ready true; opus: quality 10/10, effectiveness 6/10, ready true. Neither reviewer established a repeatable incremental effectiveness gain. The loop stopped after the three additional rounds, without dual 10/10 convergence. These scores cover source before this evidence-only addition.

The incremental comparator was each published PR at extension start, not the older pre-PR baseline. Actors used GPT-6.1 Sol/high (the configured CLI default) and GPT-6.3 Astra/medium. No price estimate is inferred from tokens. Input includes cached input; output can include reasoning. Commands and elapsed time are separate measures.

## What was tested and retained

Round 6 tested a shorter global test-design paragraph, then rejected it. All eight submissions passed the original and structurally different correct implementation and caught 13/13 specified faults. The task was at ceiling and exposed to the author; workdir names revealed arms. No functional gain was demonstrated.

Round 7 tested a consolidated cleanup skill with a conditional equivalence reference. Raw case details were logically withheld until source freeze; the case adapted an exposed training family. All eight suites passed both required implementations and caught 14/14 specified faults. All four Sol test outputs were byte-identical across arms. None of the four candidate actors read the new reference: the implementation-transformation path was unmeasured. Output and elapsed time rose in both models; commands changed 15→14 on Sol and stayed 8→8 on Astra. This did not show consistent burden reduction.

Opus found the conditional trigger could hide the truthiness/normalization warning and that the look-alike domain-rule warning had disappeared. Round 8 restored the exact published runtime, registry and provenance (diff-simplification 0.3.0, bootstrap-repo 0.3.4). No new model run was needed for that byte-identical restoration.

An exploratory Opus check found a shared missed fault: clearing prior audit entries. All eight generated suites missed it. This is separate from the 14 predefined faults, not complete contract coverage. The original exploratory code/results are retained; a sampled casefold implementation passing is not a universal equivalence proof.

This extension retains 16 model runs for PR #9. It changes no final runtime instruction relative to the published starting PR.

## Evidence and replay

`experiments/roundN/design.json` identifies frozen source, input and evaluation-code hashes. Frozen case directories contain `inputs/` and separate `current/` (published start) and `candidate/` source. The round-7 generic runner exposure string was incorrect; its retained correction and the specific plan describe actual logical withholding. These were small synthetic confirmations, not external benchmarks or production measurements.

Each `experiments/roundN/trials/<case>/<model>/<arm>-<repeat>/` retains the request, usage, before/after hashes, complete executed commands and their outputs, file-change events, final reply and changed test contents under `outputs/`. Temporary host paths in text metadata are aliased and trailing whitespace in final replies is normalized. Rejected diffs are escaped in `*.patch.json`, with the original digest, so their required blank context lines remain intact. Raw source, fixture and generated test bytes are unchanged. Original-record digests and the retained-file manifest identify those different representations. Old experiment arms are rejected candidates, not the final package.

For an offline cleanup replay, copy the raw fixture to a disposable directory, overlay the saved trial `outputs/`, and run the corresponding oracle against that copy. Round 6 PR9 uses `experiments/round6/grade_dispatch.py`; round 7 uses `experiments/confirmation7-pr9/oracle/grade_routes.py`. The oracle and raw fixture paths retain their relative layout. PR10 oracle scripts validate fixture calibration; reviewer accuracy and evidence scope require reading replies together with `actions.json`. Do not execute saved shell transcripts. The exploratory extra script assumes its original trial layout; reconstruct workspaces from frozen inputs and outputs before adapting that path.

To repeat a model run, restore its frozen inputs and delivered arm: global source as `AGENTS.md`, skill package under `skill/`, plus the unchanged global starter for route cleanup. For that case initialize a synthetic Git base with the protected inputs and leave the task-added test untracked, as the plan specifies. Give the saved prompt to `evaluations/reviews/tools/codex_session.py` in a fresh opaque workspace with the recorded model/effort, workspace-write access and 300-second limit. Keep oracle and plan outside. A fresh run is new evidence, not an exact reproduction of stochastic output.

The [final checks](final-checks.json) record required repository suites and snapshot integrity. The [manifest](manifest.json) checks retained-file integrity. No PR was merged. Integrate PR #10 first; when reconciling the four shared files in #9, retain code-review 0.1.12 and bootstrap-repo 0.3.4 alongside both PRs' changes.
