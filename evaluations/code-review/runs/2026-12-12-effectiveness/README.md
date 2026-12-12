# Three additional effectiveness rounds

The user authorized rounds 6–8 after the original five-round limit. All three completed through Astra 6.3 (Codex CLI, high effort) and independent Claude Opus 5.5 (Claude CLI, high effort). The [review ledger](review-loop.json) records exact source commits, individual scores, findings, dispositions and the stop condition. The historical five-round record is unchanged.

Final ratings: astra: quality 10/10, effectiveness 5/10, ready true; opus: quality 9/10, effectiveness 5/10, ready true. Neither reviewer established a repeatable incremental effectiveness gain. The loop stopped after the three additional rounds, without dual 10/10 convergence. These scores cover source before this evidence-only addition.

The incremental comparator was each published PR at extension start, not the older pre-PR baseline. Actors used GPT-6.1 Sol/high (the configured CLI default) and GPT-6.3 Astra/medium. No price estimate is inferred from tokens. Input includes cached input; output can include reasoning. Commands and elapsed time are separate measures.

## What was tested and retained

Round 6 tested grouped reporting and probes aimed at material uncertainty. All eight reviews found both blockers, but costs were mixed and one candidate overstated what a default-limit probe verified. The case was exposed, explicitly requested brevity and revealed arm labels in workdir names. Those limitations remain recorded.

Round 7 tested a consolidated review skill on a reviewer-designed statement task with flawed and clean variants. Raw cases/plans/graders were logically withheld until source freeze; workdirs were opaque and the natural request contained no brevity cue. Both arms found both blockers in all eight flawed reviews, returned zero findings in all eight clean reviews, accounted for every criterion and made no unsupported executed-check claim or file edit. This was parity at ceiling, not a measured gain.

Output rose in all four model/variant cells (2%–23%). Sol commands rose 13→14 on flawed A and 12→16 on clean B; Astra stayed 6→6 in each. Total input fell in three cells, but that does not establish a net saving. The predeclared requirement for fewer clean-B commands or output in both models failed. The broad rewrite also lost an explicit trust-boundary trace cue.

Round 8 restored the published review/probe workflow and retained three narrow clarifications: name every criterion and group only shared support; inspect missing/unintended side effects; limit verification claims to violations the executed inputs and observations could expose. The final package is code-review 0.1.12, bootstrap-repo 0.3.3. Four candidate-only exposed regression guards (completion-unprompted and ticket-close, once per model) passed without writes. They are not paired effectiveness or cost measurements. Ticket-close retains its historical held-out label in the original suite, but has repeatedly been author-exposed.

This extension retains 28 model runs for PR #10: 24 matched development/confirmation runs and four final regression guards. The final three clarifications have no measured causal effectiveness gain.

## Evidence and replay

`experiments/roundN/design.json` identifies frozen source, input and evaluation-code hashes. Frozen case directories contain `inputs/` and separate `current/` (published start) and `candidate/` source. The round-7 generic runner exposure string was incorrect; its retained correction and the specific plan describe actual logical withholding. These were small synthetic confirmations, not external benchmarks or production measurements.

Each `experiments/roundN/trials/<case>/<model>/<arm>-<repeat>/` retains the request, usage, before/after hashes, complete executed commands and their outputs, file-change events, final reply and changed test contents under `outputs/`. Temporary host paths in text metadata are aliased and trailing whitespace in final replies is normalized. Rejected diffs are escaped in `*.patch.json`, with the original digest, so their required blank context lines remain intact. Raw source, fixture and generated test bytes are unchanged. Original-record digests and the retained-file manifest identify those different representations. Old experiment arms are rejected candidates, not the final package.

For an offline cleanup replay, copy the raw fixture to a disposable directory, overlay the saved trial `outputs/`, and run the corresponding oracle against that copy. Round 6 PR9 uses `experiments/round6/grade_dispatch.py`; round 7 uses `experiments/confirmation7-pr9/oracle/grade_routes.py`. The oracle and raw fixture paths retain their relative layout. PR10 oracle scripts validate fixture calibration; reviewer accuracy and evidence scope require reading replies together with `actions.json`. Do not execute saved shell transcripts. The exploratory extra script assumes its original trial layout; reconstruct workspaces from frozen inputs and outputs before adapting that path.

To repeat a model run, restore its frozen inputs and delivered arm: global source as `AGENTS.md`, skill package under `skill/`, plus the unchanged global starter for route cleanup. For that case initialize a synthetic Git base with the protected inputs and leave the task-added test untracked, as the plan specifies. Give the saved prompt to `evaluations/reviews/tools/codex_session.py` in a fresh opaque workspace with the recorded model/effort, workspace-write access and 300-second limit. Keep oracle and plan outside. A fresh run is new evidence, not an exact reproduction of stochastic output.

The [final checks](final-checks.json) record required repository suites and snapshot integrity. The [manifest](manifest.json) checks retained-file integrity. No PR was merged. Integrate PR #10 first; when reconciling the four shared files in #9, retain code-review 0.1.12 and bootstrap-repo 0.3.4 alongside both PRs' changes.
