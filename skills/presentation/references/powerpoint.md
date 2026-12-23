# PowerPoint authoring and inspection

Use the host's available editor, package inspector, validator and renderer for the checks each supports. For critiques prefer in-memory inspection. Keep any necessary scratch files and disposable copies in a temporary directory outside the workspace and delivery folder. Treat missing capabilities separately. An absent renderer limits visual conclusions even when the file can be edited safely.

## Build for the next edit

For a new reusable deck, define theme fonts and colors before laying out content. Bind elements to theme roles. Repeating a hex value gives the same initial appearance but breaks later restyling. Put recurring elements on the appropriate master or layout. Give each repeated frame named title and content placeholders and populate them through the layout. Use sections for navigation in a long deck. In a disposable copy, add another slide using the layout and change a theme color. Verify the new slide inherits the frame and existing themed elements follow the change. Report any fixed styling that limits requested restyling.

Choose the native object for the user's next action. Use a chart with its data for changing values, a table for editing cells and grouped shapes with connectors for rearranging a process. Identify which parts of a reconstruction must remain editable. A screenshot cannot establish hidden data. Request unavailable values before reconstructing a chart. Disclose flattened elements.

With PptxGenJS 4.0.1, set the canvas before adding slides. For example, use `pres.layout = "LAYOUT_WIDE"` for a 13.33 × 7.5 inch grid. Use `defineSlideMaster` to define a layout, select it with `addSlide({ masterName })` and target a named text slot with `slide.addText(text, { placeholder: name })`. Verify the slot exists because a typo can produce a separate text box. Use `addChart` for charts. For a theme-linked shape fill use `fill: { color: pres.SchemeColor.accent1 }`. Confirm the shape stores `a:schemeClr` and that the saved theme defines the desired accent. Setting only the theme fonts leaves the stock colors in place.

## Localize a change before writing

1. Inspect slide order, dimensions, theme, masters, layouts, notes and affected objects. Within the package, follow the slide IDs in `ppt/presentation.xml` through `ppt/_rels/presentation.xml.rels`. Filename numbers can differ from presentation order. Follow each part's own relationships to its dependencies.
2. Find all consumers of a shared part before editing it. A static footer may live on the layout or master. Footer placeholders can store separate text on each slide. Change only the intended owner and in-scope copies. Preserve exceptions, check dependent slides and test future inheritance on a disposable new slide when requested.
3. A duplicated slide can still point at the original chart and workbook. For an independent edit, clone or recreate the chart and its embedded data, redirect only the copy and verify both values independently. Check notes separately because a duplicate may omit them. If isolation is unavailable, stop before changing shared data.
4. Preserve styled text runs, fields and hyperlinks. With python-pptx 1.0.2, edit the affected `run.text` when the match fits one run. Assigning `paragraph.text` or `text_frame.text` can remove styling, links and fields. Inspect the paragraph XML when mapping an edit across runs or fields. The `paragraph.runs` collection omits `a:fld` elements such as slide numbers.
5. Treat template examples as placeholders for design only. When filling a template, account for unused slots including portraits, icons and captions. Remove only confirmed sample content within scope. Check for stale example claims and residual prompts.

## Verify structure and data independently

- Compare package diagnostics with the source using the same validator when available. Check for unresolved internal targets, missing content types, duplicate shape IDs within a slide and references to deleted animation targets. Preserve unrelated effects. A successful reopen can miss chart-specific failures.
- For stacked bar or column charts replace outside-end labels (`outEnd`) with `ctr`, `inEnd` or `inBase` where they fit. Check every referenced chart axis ID (`axId`) against the axis definitions, including secondary axes. Use a chart-aware validator where available. If the host lacks one, say which checks were manual and which remain open.
- Follow the chart relationship to the embedded workbook. Match each series formula and category range to its actual sheet and cells. Compare stored chart points by index against those cells and the source, including blanks. A text extractor can report cached 47 while the corresponding workbook cell still holds 42. Never refresh an external link to resolve a discrepancy.
- For a local edit, compare protected slides, notes and shared parts before and after. Inspect affected renders alongside the originals. Check diagnostics and slide counts against the requested order, accounting for hidden slides and any auto-paginated tables. If the renderer omits slides, identify the missing coverage.
