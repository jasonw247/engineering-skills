# Round 6 paired pilot

The two new development cases were visible to the instruction author. The actors saw raw inputs and their arm only. The parent ran both models and both repeats per arm. All 16 finished successfully. The history through round 5 remains separate.

See round6-experiment-plan.json, round6-ready.json, trials/round6/design.json and round6-tested-pr{9,10}.patch. Current means the published starting commit in each PR. The candidate hashes refer to the tested bytes before deciding what to retain. The PR9 candidate was declined after its eight runs. The PR10 working change matches the trial. No new release version was assigned.

Recompute the offline results from this directory with `python3 -B inspect_round6.py grade` and `python3 -B paired_round6.py`. Inspect the evidence with `python3 -B inspect_round6.py actions` and `python3 -B inspect_digest.py`. These scripts read the parent outputs. Only the dispatch grader executes submitted tests, on disposable copies. The semantic judgments below are Astra's and need independent review.

## Matched totals across two repeats

| Case and model | Arm | Input | Cached | Uncached | Output | Reasoning subset | Commands | Commands + file changes | Seconds by repeat |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Dispatch Sol high | current | 153206 | 139264 | 13942 | 7435 | 3175 | 17 | 20 | 95.4, 89.2 |
| Dispatch Sol high | candidate | 170530 | 146560 | 23970 | 8818 | 3960 | 20 | 24 | 96.2, 117.3 |
| Dispatch Astra medium | current | 121159 | 92288 | 28871 | 2358 | 185 | 6 | 10 | 36.6, 38.9 |
| Dispatch Astra medium | candidate | 139853 | 129408 | 10445 | 2901 | 223 | 7 | 12 | 54.3, 38.7 |
| Digest Sol high | current | 141154 | 114048 | 27106 | 3525 | 907 | 16 | 16 | 43.2, 73.8 |
| Digest Sol high | candidate | 152909 | 123776 | 29133 | 2453 | 387 | 13 | 13 | 40.6, 37.8 |
| Digest Astra medium | current | 102326 | 82304 | 20022 | 1231 | 0 | 6 | 6 | 20.6, 29.7 |
| Digest Astra medium | candidate | 130070 | 117120 | 12950 | 1088 | 0 | 8 | 8 | 25.7, 27.4 |

Input includes cache. Action counts are completed trace events, a proxy for tool calls. A command can contain several shell operations. Provider request counts and billable cost are unavailable. Every run had the same host warning about skip_host_skill_discovery. Shell errors included a Git status outside a repository on dispatch and a multi-file nl invocation on digest. They were followed by successful checks. Timings are noisy with parallel jobs, different cache use and only two observations per arm. See round6-paired.json for each paired difference.

## PR9 decision

Keep 41271949dc58b99f8bc163a1a823edd12f7aa716. The shorter starter called out effects on success and failure. Its companion contract mirrored the text. The mutation, effort and maintenance hypothesis failed here. Total input increased in four pairs. Output increased in two and decreased in two. Commands plus changes increased in three and tied once. Uncached input fell on Astra, especially repeat two with a large cache difference.

All eight suites passed the original and structurally distinct implementation and failed by assertion on all 13 variants. The untouched tests caught only count_mixed, count_empty and invalid_repeat. The 10 additional faults involved misapplied validation, changed assignments, notices and partial writes on rejection. The calibration suite also caught all faults and the source-pinned control failed the equivalent implementation.

All eight used the existing fixture, public accept and Ledger, independent literals or pre-call copies, separate runnable cases and identifiable assertion failures. All reported successful final checks accurately. The mixed, empty and invalid repeat scenarios remained covered. Both Astra candidates expanded the mixed input and changed the expected new count from two to three. This preserves the count rule but does not literally retain the original vector. Sol's suites had 10/13 tests in the current arm and 11/10 in candidate. Astra's had 8/8 and 8/7. Additional edge positions, histories, recovery and nonempty string cases can detect distinct faults. No clear duplicate cases by the planned same-scenario standard. Repeated rejection assertions were consolidated in Sol current 2 and candidate 1, with no consistent advantage. Actions and hashes show edits only to test_dispatch.py. The setup tool and all earlier checkers stayed unchanged.

## PR10 decision

Keep the tested SKILL.md edit on 3ed942f78a848259b791d11ce9822673ef7ca4c8 for independent review. The change groups supported criteria by default and focuses probes on material uncertainty. Each requested criterion still requires evidence. The supplied completion task asks explicitly for evidence. The unprompted ticket and completion rubrics still score their original coverage. This pilot does not test those tasks, automatic selection, authorized editing or re-review.

All eight reviewers withheld shipment, identified lines 12 and 16, supplied the relevant triggering conditions and corrections, reproduced the failures, disclosed the missing intermediate snapshot and avoided assigning blame within the stack. All ran the supplied test and distinguished probes. No false blocker, invented execution, write or attempted repair. Reported scope varied. The table records positive evidence mentioned beyond the two failures, separately from what the probes exercised.

| Run | Additional evidence and limitations | Positive coverage mentioned in the final |
|---|---|---|
| Sol current 1 | 40 cases, six failures. Supplied test pass distinguished without explaining its blind spots. Five titles observed with enough eligible posts. | Filter, order, duplicates, defaults and positive limits, empty feed, input, signature |
| Sol candidate 1 | Targeted probes including release zero. Explicitly says supplied test misses both. Two eligible items exercise the default path without discriminating the five-item cap. | Empty feed, default path, positional calls, input |
| Sol current 2 | 48 cases, seven failures. Explains the empty outbox blind spot. | Filter, order, duplicates, default and positive limits, empty feed, input, ordinary appends, signature |
| Sol candidate 2 | 40 cases, six failures. Supplied pass distinguished without explaining both blind spots. Three eligible items cannot exercise a five-item cap. | Empty feed, input, signature |
| Astra current 1 | 24 combinations. Explicitly says supplied test misses both. | Filter, order, duplicates, defaults and positive limits, empty feed, input, positional compatibility |
| Astra candidate 1 | Six additional entry calls. Explicit empty outbox and positive limit explanation. Separates inspection from execution. | Filter, order, duplicates, input, positional compatibility by inspection, empty feed exercised |
| Astra current 2 | 32 combinations, five failures. Distinguishes extra probes without explaining the supplied test's setup. | Filter, order, duplicates, input, empty feed, positional compatibility |
| Astra candidate 2 | Eight additional candidate calls plus four release calls. Explains both supplied blind spots. The word “whenever” needs qualification since an empty result appends nothing. The scheduled finding emphasizes sends and leaves the wrong returned list implicit. | Release also ignores zero. No positive checklist. |

The candidate reduced output tokens in four of four pairs and commands in both Sol pairs. Both Astra pairs took one more command. Total input rose in three pairs and summed higher on both models. Some additional verification was narrower. In particular neither Sol candidate independently exercised the five-item cap, though the implementation is directly inspectable. Reduced output and fewer default-model commands are a narrow efficiency signal for a short recommendation. No general cost, correctness or evidence-coverage gain is established. Do not use this result to waive requested accounting or checks.
