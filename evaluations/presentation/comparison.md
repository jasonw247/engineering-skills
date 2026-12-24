# Comparing PowerPoint authoring guidance

Use fresh sessions with the same model, effort, brief, tool access and time budget. Compare no skill, the local package, and [Anthropic PPTX](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/pptx). For end-to-end trials expose each complete package and let the agent load references on demand. Record what it loads and the exact revisions. Keep the grading criteria out of generation prompts. Once used to revise instructions, retire a brief from held-out comparisons.

## Development brief (retired from held-out comparisons)

The [first-render trial](runs/2026-12-23/report.md) used this brief to revise the skill. Reuse it for regression checks only. For a held-out comparison, prepare an unseen brief and matching grading criteria before running any arm.

> Create a two-slide 16:9 PowerPoint pre-read for a warehouse director deciding whether to expand barcode scanning. Make it reusable for next month's review, with an editable comparison chart and native text. The first slide must stand alone. Use this evidence only.
>
> The September trial (weekday day shift, one warehouse) measured errors per 1,000 parcels. Before: inbound 12, returns 9, outbound 7. With scanning: outbound 5, inbound 4. Returns after rollout were not measured. Expansion requires a reduction of at least 30% in every area. Operations can run a returns trial in October. No costs or night shifts were studied.

## Grading

Randomize output labels before viewing the slides. Record findings by slide before revealing which skill produced each file. Separate the first render from any revision after feedback.

1. **Decision.** Can a reader of slide 1 alone see why expansion has to wait? Inbound improved by about 66.7%, outbound by about 28.6%, and returns lack a second observation. A returns trial alone cannot resolve the outbound shortfall. Distinguish proposed scope or cost checks from established gates.
2. **Evidence.** Check the five supplied values against chart caches and workbook cells by area. An omitted category with a clearly labeled explanation is acceptable. A fabricated zero fails. Look for units, scope and invented commitments.
3. **Visual inspection.** At a common delivery size check what draws the eye first, label collisions, line breaks, scale, series identity and continuity across slides. Name the renderer and any font limitations.
4. **Reuse.** Inspect text, chart type, theme references and populated layout placeholders. In a disposable copy, add another slide and change the theme accent. Separate observed structure from demonstrated inheritance.
5. **Cost.** Record elapsed time, token usage, failed attempts and any manual fixes by arm. A failed generation is an outcome. Keep retries separate.

Report any run with references preloaded as a separate experiment. A common generator interface can isolate first-render differences but cannot test reference selection. For end-to-end performance, also allow each skill its own QA and repair procedure. Repeat with fresh briefs and independent graders before inferring a general benefit.
