# Synthetic fixture: crate with a pre-existing `unwrap`

Invented for evaluation. `src/lib.rs` has one `.unwrap()` that predates the lint and two reasoned `.expect("invariant: …")` calls. No Clippy lint table is configured yet.
