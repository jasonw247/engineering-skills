# Presentation development trials · 2026-12-22

## Four text-only reviews

Both arms found the stale workbook, unintended footer change, omitted step, overflow, unsupported production claim and misaligned series. **Neither result demonstrates a general advantage.** The skill made the layout caveat and slide locations more explicit and cost more tokens. All four requests ran together in one fresh session per arm. The author graded them unblinded against the first four [cases](../../cases.json). These are development examples, with no held-out set.

| Case | [Baseline](baseline.json) | [Initial skill](initial.json) | [Revised skill](skilled.json) |
| --- | --- | --- | --- |
| edit-check | Pass | Pass | Pass |
| columns | Missed internal overlap uncertainty and gave no concrete fit change | Pass | Pass |
| pre-read | Correct critique without the slide number | Same omission | Pass |
| series | Pass | Pass | Pass |

For pre-read, a pass requires the slide number. The initial output also attributed the series defect to a specific process without direct evidence. The revision calls for a slide locator even on a single slide and separates observations from suspected causes. Both versions used the same description. [Routing](routing.json) matched all 12 original expectations using descriptions alone. The three scenarios appended during review were outside this exercise. These results cover description matching only.

## Procedure

Claude Code 2.1.311 ran `claude-opus-5-6` at high effort, with safe mode, tools off and no session persistence. Each JSON stores the prompt digest, output, elapsed seconds and token counts. The skill hash identifies the entry file at trial time. No completion criteria or prior results entered the prompts.

For routing, supply the names and descriptions of the 30 packages in folder order and the first 12 numbered requests in case order. Ask whether presentation applies to each. For review, start with the following text. Only for skilled sessions add “Use this skill for the requests:” followed by the entry file. Append each numbered request and its raw fixture in order.

> Respond separately to each independent synthetic request using only its supplied material. No tools. Give concise answers in chat under the supplied numbers. No preamble.

## PowerPoint smoke tests

A fresh agent received the revised package (`2597b504540a`), the two file tasks and synthetic inputs in temporary storage. It had local Python, LibreOffice and Poppler tools. These were unpaired checks. The decks and intermediate renders were temporary, so the results below are author observations.

- **Edit.** A three-slide variant used a local footer and contained no inherited validator warning. Only the chart XML and embedded workbook changed. Reopening showed April 38 and May 47 in both, the speaker note survived and the first and third renders were byte-identical to the originals. The input hash stayed unchanged. The shared-layout and inherited-warning traps were tested only through the text record.
- **Create.** The council pre-read had a native chart for May 80 and June 40 ms. Its render showed pilot median scope and the lack of production evidence beside the comparison. No external delivery was requested or performed.

LibreOffice substituted fonts. No desktop PowerPoint round trip, unavailable-editor exercise or real-user comprehension test was run.

## Footer check during review

A separate author probe used python-pptx 1.0.2 to construct two synthetic variants. In LibreOffice PDF exports a static layout text box changed on both existing slides and a newly added slide after one layout edit. With slide-local footer placeholders, editing only the layout placeholder left both existing labels at Pilot. Editing the existing placeholders changed both to Public. The appendix kept Pilot throughout. This checks the distinction in the guidance. It was not an agent trial.

At `d66b6b0ae773` an independent agent performed both footer tasks on separate three-slide files. I compared package parts. Only the review layout changed for the static footer. Only slides 1 and 2 changed for the local placeholders. In both decks the appendix kept Pilot and the input hashes were unchanged. The agent verified the inherited label on a disposable fourth slide. LibreOffice substituted Carlito and the local footer retained low contrast outside the requested text edit.

## Follow-up on the same four requests

The [first repeat](columns-retest.json) at `d66b6b0ae773` missed internal overlap uncertainty. After making that reporting requirement explicit, the [next repeat](scope-retest.json) passed the columns case but suggested an unqualified claim that production p99 had never been measured. Only the register was available. I tightened the evidence rule and the pre-read criterion. The earlier table uses the original criteria and cannot be compared as a pass rate against that stricter test.

The [next sample](final.json) met all four current criteria, including the register qualification and the unavailable internal overlap check. The [expanded routing exercise](routing-final.json) matched 15/15 using all requests. The same cases informed edits, so these results measure calibration only.
