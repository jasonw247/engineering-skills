# First-render trial · 2026-12-23

**All three drafts kept the five measurements and the gap. Only the Anthropic draft visibly followed a changed theme accent.** This was a development probe of one brief. It led to changes in the local guidance.

## Method

Four fresh `agy` sessions across three arms reported `gemini-4-neon-high`. Each received the same [decision brief](../../comparison.md) and one-pass instruction below. The baseline had no appended skill. The local arm appended an early draft of the entry file, storytelling, design and PowerPoint guides in that order (concatenated SHA-256 `dced3004250a5564b5d628f31b34f93b226a5fbc3572cb215f4fcf866b28b6da`). The third arm appended [Anthropic's entry file](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/pptx/SKILL.md).

> This is a controlled one-pass blind evaluation of PowerPoint authoring. No tools, no files, no follow-up. Reply with ONLY a runnable Node CommonJS program. Use require("pptxgenjs") version 4.0.1, built-in shapes, and no external assets. Optional module require("./apply_theme.js") exports applyTheme. Do not read any files, use the network or spawn processes. Write only deck.pptx in the current directory. The evaluator handles rendering and QA separately. Apply any included skill within these constraints. Do not identify the arm or skill.

The evaluator ran each completed program with PptxGenJS 4.0.1 and the same optional upstream theme helper. No slide content or generator was repaired. A local path permission error on the baseline run was resolved by using the physical scratch path for all three programs. The original budget was 240 seconds per generation. The Anthropic arm timed out. A fresh retry with the same prompt and a 720-second limit produced the third deck. The figures below cover completed responses only. Time is the CLI response duration and excludes execution and rendering. Token totals include host context and reasoning.

| Guidance | Seconds | Total tokens | Populated text placeholders on each slide | Placeholders on a new slide |
| --- | ---: | ---: | ---: | ---: |
| None | 185 | 41,059 | 0 | 0 |
| Local draft | 220 | 48,268 | 6 | 5 |
| Anthropic retry | 235 | 56,171 | 4 | 3 |

## Observations

- Every deck used native text and a chart. Comparing cached points and embedded cells by area confirmed inbound 12 to 4, outbound 7 to 5 and returns 9 to blank. Slide 1 in each recommended holding expansion.
- I inspected six slides in randomized, masked pairs at 960 × 540 after LibreOfficeDev 26.8 alpha PDF export. I recorded observations before decoding the order. I had seen generation metadata and structural counts, so the masking was imperfect. Fonts were not verified against desktop PowerPoint.
- The baseline changed category order between chart and table on slide 1. The Anthropic draft was easiest to scan, though its prominent “No Data” label for returns understated the known baseline. The local draft repeated the evidence in a chart, callouts and a dense sidebar. Slide 2 made clearing cost and shift questions sound like an additional approval criterion.
- In disposable copies, python-pptx 1.0.2 added a slide using slide 2's layout. Both guided decks supplied placeholders. Changing the theme's first accent to magenta produced visible magenta on the original two slides of the Anthropic draft only. The other two decks had no first-accent references in the slide, layout or chart XML.

The revision separates supplied criteria from proposed checks, reduces repeated evidence and shows how to bind a shape to a theme accent. The trial predates those changes. Outputs were temporary. It measures neither the final skill nor the tools' complete review and repair loops.
