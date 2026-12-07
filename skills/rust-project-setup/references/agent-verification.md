# Checks for agent-written Rust

Use this when configuring the deterministic checks a host runs on agent-produced changes. The host owns the stages, repair limits, and reviewer separation; this note covers only the Rust-specific parts.

## Isolation is required

`cargo check`, `cargo clippy`, and `cargo build` execute build scripts and proc-macros, and tests execute arbitrary code. Running any of them on an untrusted candidate runs its code. Cargo has no built-in sandbox, so isolation must come from the operating system: a microVM or gVisor for multi-tenant use, a rootless container with no network and cgroup CPU, memory, and process limits for single-tenant use, or bubblewrap, Landlock, or Seatbelt for the inner loop. Cargo has no memory limit of its own.

Hooks that a coding host runs outside its sandbox (for example a post-edit hook running `cargo check`) execute agent-written build scripts unsandboxed unless the hook wraps the command itself. Check the host's documentation for which hook exit codes actually block.

## Gate the exact candidate

- Check out the candidate in a fresh worktree and confirm it is clean. Cargo's freshness tracking is mtime-based, so the agent's incremental target directory can mask a stale result. Reuse a warm dependency cache, not the agent's own target directory.
- Key results by tree hash, `Cargo.lock` hash, `rustc -Vv`, tool versions, and flags.
- Fetch with network access only from approved inputs outside the candidate checkout: the approved manifests, `Cargo.lock`, toolchain file, and Cargo configuration (`cargo fetch --locked`; advisory checks need the database). Candidate Cargo configuration can redirect registries and name credential providers, so it never takes part in a networked step.
- Treat any change to `Cargo.lock`, a manifest, the toolchain file, or the effective Cargo configuration (`.cargo/config.toml` and the legacy `.cargo/config`, at any directory level) as a dependency change requiring approval before anything is fetched or built.
- Give the candidate the fetched dependency cache read-only or as a disposable copy, and run everything that executes candidate code offline with `--frozen`.
- Give every layer a timeout: nextest `slow-timeout`/`terminate-after`, cargo-mutants `--timeout`, and an outer limit.

## Spend no model turns on mechanical fixes

rustc and Clippy suggestions carry an applicability: `MachineApplicable`, `MaybeIncorrect`, `HasPlaceholders`, or `Unspecified`. `cargo clippy --fix` applies only the machine-applicable subset. Run it first on the clean candidate (it refuses a dirty tree), then `cargo fmt`, and commit the result as the new candidate. Then pass the remaining diagnostics on, trimmed to the rendered message and primary span, with `MaybeIncorrect` suggestions as hints rather than edits. Suggestions live on child diagnostics (`children[].spans[]`) in `--message-format=json` output.

```sh
rc=0  # not `status`, which zsh reserves
cargo clippy --frozen --workspace --all-targets $FEATURES --message-format=json > clippy.json || rc=$?  # FEATURES: the project's supported combination
jq -c --arg root "$(pwd -P)/" 'select(.reason=="compiler-message")
  | {package: (.manifest_path | ltrimstr($root)), target: "\(.target.kind | join(",")):\(.target.name)"} + (.message
  | {code: .code.code, level, rendered,
     span: (.spans[] | select(.is_primary) | {file_name, line_start, line_end, column_start, column_end})})' clippy.json || rc=$?
exit "$rc"  # Cargo can fail before emitting a diagnostic, and jq exits 0 on the empty file
```

Run it from the checkout root without `--manifest-path`: Cargo then reports manifest paths under the physical working directory, which `pwd -P` matches, while `$PWD` can be a symlinked spelling (`/tmp` for `/private/tmp` on macOS) and `--manifest-path` makes Cargo repeat whatever spelling it was given.

Clippy has no native baseline. On a tree with legacy warnings, run the same command on the base and report the candidate warnings the base does not account for, keyed and compared as in the ratchet audit in [lint policy](lint-policy.md), with the same stated limit. For a lint covered by ratchet expectations, take the diagnostics from that forced audit; the ordinary run reports nothing inside an expected scope.

## Signals for the reviewer, not things the agent may trade away

- New `#[allow]`/`#[expect]` attributes: agents commonly silence lints instead of fixing them.
- New `unsafe`.
- Edits to existing tests or test oracles.
- Dependency changes.
- Surviving mutants from `cargo mutants --in-diff` on changed non-test code. Agent-written tests often execute code without asserting on its behavior, and line coverage hides this.

Agent compile failures are mostly name resolution and type or trait mismatches, not borrow-checker errors. Regressions that pass compile and lint are semantic: wrong numeric types, changed `Option`/`Result` semantics, blocking calls in async code, and `select!` cancellation hazards. No lint detects the `select!` hazards, so they belong in the review rubric, along with whether an abstraction is warranted and whether tests verify behavior.
