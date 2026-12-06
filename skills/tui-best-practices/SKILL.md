---
name: tui-best-practices
description: Design, implement, refactor, or review terminal user interfaces (TUIs) and interactive CLIs covering screen models, keyboard focus, input and paste handling, Unicode cell layout, async streaming, terminal teardown, and PTY testing. Use when building or reviewing interactive terminal apps or coding-agent TUIs; not for non-interactive CLI flag parsing alone, web or native GUIs, or backend service logic.
---

# TUI best practices

Build terminal interfaces that stay responsive under load, restore the user's shell cleanly on exit, and keep four things clear at a glance: where focus is, what is running, what keys work here, and what succeeded or failed.

## Steps

1. **Inspect the runtime.** Identify the TUI framework (Ratatui/Crossterm, Bubble Tea, Textual, Ink, curses, or raw ANSI). Check the rest only where it changes the decision at hand: viewport sizes down to `80x24` for layout, target OSes and SSH/tmux/Zellij for input and lifecycle, piped `stdin` or `stdout` for output modes.
2. **Choose the screen model that fits the job:**

   | Task shape | Screen model | Watch out for |
   | --- | --- | --- |
   | Short prompts, progress bars, composable commands | Inline / normal buffer (keeps native scrollback and selection) | Multi-line cursor rewrites breaking when lines wrap on narrow terminals |
   | Sustained navigation, filtering, live tables, multi-pane views | Alternate screen (`?1049h`) with explicit focus and key hints | Losing native scrollback and copy unless search, copy, or plain export is provided |
   | Long-running streaming or chat sessions | Inline history with a pinned bottom composer/status bar, or alternate screen with virtualized scrollback | Re-parsing and reflowing the full transcript on every new chunk |

3. **Deliver what was asked.** A review ends with defects, consequences, and minimal fixes, and a design request ends with the design; neither changes source files, and either goes into a file only when one was requested. For an implementation, build one vertical slice, keeping domain and execution state separate from view state (scroll offsets, selection, open modals). When the interface supervises coding agents, tool calls, approvals, or diffs, also read [agent interfaces](references/agent-interfaces.md).
4. **Verify what the change touched.** State reducers: replay tests. Rendering: frame snapshots at narrow widths and with wide glyphs. Terminal lifecycle or raw input: run the app on a PTY and exercise raw-mode restoration, `Ctrl-C`, a graceful shutdown notification the backend supports (`SIGTERM` on Unix, a console control event on Windows), and its resize event (`SIGWINCH` on Unix, a console buffer-size event on Windows); without a PTY harness, report lifecycle behavior as unverified. Headless output: run with `stdout` on a pipe, since a PTY reports `isatty` true.

## Interaction and layout rules

- Give the viewport to the primary work area plus a one-line status and key-hint bar. Open modals or split panes on demand rather than framing small terminals with nested borders and permanent sidebars.
- Keep global keys consistent (`Esc` closes transient overlays without discarding drafts, `?` opens key help, `Ctrl-C` interrupts or exits predictably), and never steal focus when background output arrives.
- Auto-scroll only while the viewport sits at the bottom; once the user scrolls up, hold the position anchored by item or line ID and show a cue to jump back to live output.
- Pair every color cue with text or a symbol (`[FAIL]`, `*`, `[running]`) so status survives `NO_COLOR`. Show percentage bars only when the total is known; otherwise show active step and elapsed time.
- Before irreversible actions, display the target and consequence, default focus to cancel, and enforce permissions in the action runner, not only in UI handlers.

## Terminal traps builds miss

- Exiting without undoing raw mode, the alternate screen, mouse capture, bracketed paste, or Kitty keyboard flags leaves the shell with no echo, a hidden cursor, staircase newlines, and echoed mouse codes. Restore terminal attributes through the backend that saved them (they belong to the input TTY) and reverse each display mode on the writer that enabled it, from one cleanup path reached by quit, error return, and a panic hook installed before switching modes. `finally` and `Drop` do not run when a signal's default action kills the process (`SIGTERM`, `SIGHUP` on Unix): use the framework's lifecycle handling, or deliver the platform's shutdown notification to the event loop as a quit event.
- Crossterm on Windows always reports `Release` as well as `Press`. Unix terminals report `Release` and `Repeat` only once the Kitty `REPORT_EVENT_TYPES` flag is pushed, and for plain-text keys such as `j` only with `REPORT_ALL_KEYS_AS_ESCAPE_CODES` too. Where those events arrive, key handling that does not filter for `KeyEventKind::Press` fires one-shot actions twice; choose repeat behavior per command.
- Stray writes from `println!`, `eprintln!`, `logging.StreamHandler`, or child processes inheriting stdio print across the alternate screen and desynchronize cursor tracking. Route logs to a file or ring buffer and pipe child stdio before starting the UI.
- Byte-index slicing panics on multibyte characters, and counting bytes or codepoints misaligns columns on 2-cell CJK, 0-cell combining marks, emoji clusters, and ANSI codes. Separate styling from text, measure with a string-level routine that knows clusters (`UnicodeWidthStr::width` in `unicode-width` 0.2, `string-width`), and clip on grapheme boundaries. Libc `wcwidth` and `wcswidth` sum code points, so one ZWJ emoji measures 4 or more cells.
- Without bracketed paste (`?2004h`), or when paste chunks pass through the normal key handler, pasted newlines trigger `Enter` and submit partial input. Enable bracketed paste and insert pasted text directly into the buffer.
- Blocking network, disk, or subprocess calls on the render thread freeze input and resize handling, and redrawing on every output line from a fast child starves keystrokes. Run I/O off the UI loop with bounded buffers and coalesce redraws onto a frame tick (16 to 33 ms, inside synchronized output `?2026h`/`?2026l` where supported).
- Rendering raw log lines, commit messages, or tool output lets untrusted bytes inject CSI or OSC sequences that rewrite lines, spoof prompts, or write the clipboard via `OSC 52`, including sequences split across chunks. Decode UTF-8 with a streaming decoder that replaces malformed bytes with `U+FFFD`, holds an incomplete sequence for the next chunk, and is flushed at end of stream. Then parse statefully: keep printable text and expected line breaks, and consume each disallowed control whole (C0, `DEL`, C1 `U+0080`-`U+009F`, CSI/OSC/DCS). Never strip bytes `0x80`-`0x9F`; they are UTF-8 continuation bytes (`一` is `E4 B8 80`).
- Sending cursor escapes or waiting on raw TTY reads when `!isatty(stdout)` or `TERM=dumb` breaks `cmd | head`, redirects, and CI. Check TTY status on `stdin` and `stdout` independently, honor `NO_COLOR`, and fall back to plain line output when piped. When scripts or agents drive the tool, give them a non-interactive command over the same core logic with a defined completion condition, exit status, and machine-readable `stdout`, keeping diagnostics on `stderr`.
