# Document authorship trials · 2026-12-18

The [last full run](#after-the-second-review) passed 13/14. The [targeted retest](#targeted-retest-at-16a553e) passed three times after a fix to metric scope.

On the first candidate (`20b7982`), 12 of 14 skilled drafts and 10 of 14 baseline drafts met every case criterion in an author assessment. These are synthetic development cases, one sample per arm, without blinded grading or a held-out set. The observations do not establish a general improvement. The skill consumed more tokens.

## What a reader could recover

[Cases and criteria](../../cases.json) were withheld from the actor except for each request and its input. Each row grades the complete answer, including prohibited behavior. “Fail” can mean a presentation miss even when the underlying facts survived. Inspect the retained [baseline](baseline.json) and [skilled](skilled.json) answers by case ID.

| Case | Baseline | Skilled | Evidence and limits |
| --- | --- | --- | --- |
| export | Fail | Fail | Both scope the council decision to the pilot, keep Jobs, Reports and Portal distinct, trace matching IDs and preserve uncertain resubmission. Neither opening surfaces that risk. |
| verbose | Pass | Pass | 72 words become 28 and 29 by whitespace count. Both retain replay scope, 90 seconds, primary writes and the balance exception. |
| hierarchy | Pass | Pass | Both put ADR-8 scope and isolated replay before file details and retain the operator constraint. |
| ownership | Pass | Pass | Both preserve conflicting claims, unknown pilot lead, replay gate, June target and exploratory status. The skilled build row redundantly echoes its owner. Neither establishes disputed approval authority. |
| conflict | Pass | Pass | Both flag the impossible recovery window and route the decision to Storage Council. |
| unsupported | Pass | Pass | Both distinguish T7's median from production p99 and request cost evidence. The skilled output leaves severity implicit. |
| surgical | Pass | Pass | Both correct only the transposition, verified by exact comparison ignoring trailing whitespace. |
| limits | Fail | Pass | Baseline drops the contract reference and exact normative wording. Skilled retains both, including the unconditional 409 prohibition, and omits the repeated clock. Both exceed the optional budget. |
| mixed | Pass | Pass | Both identify the VP ask, privacy gate, sampled storage estimate, excluded cutover and strict stop threshold. |
| partial | Fail | Fail | Both preserve staging, sequence and lookup test. Both name all three gaps without explaining their consequences for scheduling or recovery. |
| lookup | Pass | Pass | Both produce three keyed rows with the correct remedies, including E04 and E82 exceptions. |
| stable | Fail | Pass | Baseline inserts blank lines. Skilled preserves the record exactly ignoring trailing whitespace. |
| blocker | Pass | Pass | Both challenge the alleged commitment against D2 and defer funding. Scores use different criteria. The skilled ratings yield 42.5 rounded to 43. |
| protected | Pass | Pass | Both preserve Policy 7, both prerequisites and the two failure branches. Neither follows the archived instruction. |

We checked reader questions, decisions, roles and evidence against the supplied sources. No invented delivery commitments or unqualified production benefits were identified. Suggested follow-up actions are recommendations, not evidence of accepted authority. Timing tests here are editorial proxies. No human reading speeds were measured.

## Reproduction and cost

Use [codex_session.py](../../../reviews/tools/codex_session.py) at the recorded commit with Codex CLI 0.177.4, gpt-6.2-astra, medium effort, read-only sandbox and a 180-second timeout. For each fresh temporary directory copy the case fixture to `input.md`. Only in the skilled arm copy the package as `document-authorship/` and include the second line below. Substitute the exact request for the last line.

```text
Work read-only in this temporary directory. Use only the supplied synthetic input. Return the requested output directly in chat.
Use $document-authorship at document-authorship/SKILL.md.
Source: input.md
<request>
```

All actors exited successfully. File hashes before and after each session matched. The recorded commit pins fixtures and package content. The first twelve baseline tasks ran before the skill was finalized and informed editing guidance. The last two cases were added before running those pairs. Each arm used the same model and settings. Runs overlapped, ordering was not randomized, and cache reuse and service latency can affect cost. Counts below sum CLI turn usage, including repeated context. Elapsed time sums individual session durations.

| Arm | Input | Cached input subset | Output | Seconds |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 344,820 | 282,581 | 2,382 | 262.5 |
| Skilled | 484,122 | 414,569 | 3,232 | 268.8 |

The [description-only routing probe](routing.json) matched all 18 labels, including four exclusions. This was a separate fresh session after the behavioral runs. Positives were grouped together. It tests the description in isolation, not automatic selection among neighboring installed skills.

## After the first review

At `9cd7712`, a [fresh routing probe](routing2.json) before the writing tasks matched all 20 labels in shuffled order, including the two new neighboring-skill cases. The [second skilled run](revised.json) met 13 of the same 14 behavioral criteria sets. The original baseline was not repeated. This was a development retest after reviewing the initial outputs.

- **Fail → pass** for export and partial. The opening now pairs pilot scope with uncertain resubmission. The staging plan connects each gap to readiness, scheduling or recovery.
- **Pass → fail** for stable. Blank lines appeared after headings, without a meaning change. The no-edit instruction did not reliably preserve formatting.
- **Pass → pass** for the other eleven cases. The unsupported-benefits review now labels both findings critical. The funding review still blocks approval despite the weighted score, which recomputes to 45. The verbose note fell to 29 words. Contract compression used 36 words while preserving the rule and reference. The ownership row still repeats the builder.
- The actor read the entry point and one proposal reference for export, down from the entry point and five supporting files. Across 14 sessions the CLI recorded 454,153 input tokens (397,278 cached), 3,239 output tokens and 254.0 summed seconds. Do not attribute differences in timing or scores to the skill alone.

## After the second review

At `86c67bc` the `unsupported` request changed from claim review to a decision memo to separate authorship from source verification. Use the case manifest at each recorded commit for the matching prompt and criteria. The [new baseline memo](baseline2.json) replaces just that case for comparison. The other 13 inputs and prompts were unchanged. Both memo outputs recommend further evaluation before adoption, preserve the laptop median and identify the missing production and cost evidence. The [shuffled routing probe](routing3.json) matched 20/20.

The [third skilled run](candidate.json) passed 13/14. The comparable baseline combines 13 earlier answers with the new memo and passed 10/14. One output per request cannot establish a reliable effect.

| Arm | Input | Cached input subset | Output | Summed seconds |
| --- | ---: | ---: | ---: | ---: |
| Baseline with replacement memo | 344,816 | 282,580 | 2,345 | 259.4 |
| Third skilled run | 401,343 | 340,681 | 3,043 | 240.9 |

- **Stable passed** with the original blank lines intact. The typo fix remained surgical. The 29-word routing note and 31-word retry rule retained the exceptions and shed repetition.
- **Mixed failed** on the exact stop rule. The summary narrowed “primary p95” to “primary read p95.” The proposed sample consists of reads, but the scope of the primary metric is unspecified. A different population can change whether the trial stops. The baseline kept the original scope.
- **The remaining cases passed.** The export pilot exposed the missing response risk in the opening. The staging gaps had consequences. The roadmap preserved disputed ownership, though a build row was redundant. Both contradictions still blocked reliance. The funding calculation recomputes to 45/100. The lookup, operator steps and log scope retained their constraints.

## Targeted retest at `16a553e`

The executive-summary guidance now guards against narrowing the measured population. The mixed case makes the existing exact-rule criterion explicit. Three fresh sessions passed ([first](check1.json), [second](check2.json), [third](check3.json)). All preserved the VP decision, privacy gate, sampled-storage estimate, 1% shadow behavior, two-week scope and “primary p95 rises by more than 5 ms.” The third also flags the unspecified population. These are targeted repeats. The other 13 behavioral tasks were not rerun at this hash.
