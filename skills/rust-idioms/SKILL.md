---
name: rust-idioms
description: Idiomatic Rust code shape (ownership and parameter types, construction, errors and panics, Drop guards, public-type evolution, design patterns, C FFI) and Canonical's Rust house style where adopted. Use when writing, refactoring, or reviewing Rust that makes these choices; not for toolchain or CI setup, or a logic fix that makes none of these choices.
---

# Rust idioms

Shape Rust the way experienced Rust developers expect, in the code the task touches. The repository's conventions come first; these defaults sit beneath them.

## Steps

1. **Scope.** Name the code-shape decisions the change or review involves, and read the matching reference first:
   - parameter types, construction, moving out of borrows, cleanup and guards, reordering fields, public-type evolution, doc examples, naming: [idioms](references/idioms.md)
   - an error type, error or panic messages, or choosing between `?`, `expect`, and a panic: [errors and panics](references/errors-and-panics.md)
   - a newtype, builder, guard, typestate, strategy or command, visitor, or `unsafe` module: [design patterns](references/design-patterns.md). Adopt a pattern only for a current need.
   - anything crossing a C boundary: [FFI](references/ffi.md)
   - a repository that follows Canonical's Rust guide, or a user who asks for it: [Canonical guide notes](references/canonical-notes.md), which name the copy of the guide to read
2. **For a review or design question, change nothing.** Report findings by the rule under Reviewing, or the recommendation. Run `cargo fmt --check` and `cargo clippy --offline` only where the environment confines writes to scratch space and has no network access, such as a sandbox that can write nowhere else and reach nothing, on a copy of the inputs: Clippy runs build scripts and proc-macros, `cargo fmt` runs whatever `RUSTFMT` names, rustup may download a toolchain the repository pins before `--offline` applies, and Cargo writes build output, `Cargo.lock`, and unpacked crates to locations the environment can redirect. Otherwise name both as not run.
3. **For an edit, apply** the idioms to the changed code; code outside the task keeps its shape. Run rustfmt and Clippy with the project's configuration and resolve what they report on that code. Clippy enforces the mechanical idioms itself (borrowed parameter types, `Default` beside `new`, `mem::take`, `.copied()`, late initialization), so spend attention on the limits the references list.
4. **An edit is done when:**
   - the code compiles on the project's edition and toolchain;
   - Clippy reports nothing new on the changed code under the project's configuration;
   - for a refactor, existing tests or a focused new one show behavior unchanged;
   - the report names the idioms applied and any deliberately declined, with the reason.

## Reviewing

A finding needs an evidenced **consequence**, such as:
- callers rejected by the API;
- allocation on a path shown to be hot;
- a semver break, or a public struct other crates cannot construct;
- cleanup that runs at the wrong time or is skipped on an exit path;
- a panic reachable from input;
- error output that loses or repeats context;
- undefined behavior or a leak at an FFI boundary;
- a clone that diverges from state it should track.

A deviation with no evidenced consequence is an optional suggestion at most. House-style conventions count only in repositories that adopted them.

Open [further reading](references/further-reading.md) only when asked for background material, and [source provenance](references/sources.md) only when asked where a rule came from.
