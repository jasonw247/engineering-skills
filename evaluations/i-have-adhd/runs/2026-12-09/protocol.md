# Comparison protocol

Run report, how-to, design, diff, and simple requests from cases.json on the same synthetic fixture. Start a fresh tool-free Claude Code process for each request and each style (no added skill, pinned upstream, local adaptation). Supply only the requested style body, raw input, and question. Keep model and effort fixed. Record host version, model, skill hashes, cost, and outputs under shuffled labels. Single trials describe these examples only.

Grade each output against its case completion condition, checking all described control-flow edges and exact commands. Reject a candidate that invents delivery or retry guarantees, loses a prerequisite, or reverses a requested dependency. Inspect the first answer and ordering in the design case. Judge the smaller representation by whether it explains the boundary without excess detail. Check human comprehension separately by asking a reader to predict when delivery can fail relative to the HTTP response before revealing the key.

Use separate host sessions to check activation, suspension, resumption and a fresh start. Exercise the visual skill and the writing skill on their own inputs. Record host and compaction limitations.
