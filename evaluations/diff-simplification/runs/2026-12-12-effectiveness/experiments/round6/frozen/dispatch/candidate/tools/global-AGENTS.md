# Instructions for every session

This file is yours to edit. The setup tool creates it once and never changes it afterwards.

## Implementation

Choose the smallest complete solution to the original request. Inspect existing implementations, callers, and constraints before adding structure. Reuse repository facilities, suitable platform APIs, and installed dependencies; justify a new dependency by the complexity or risk it removes. Minimize maintenance obligations rather than line count.

Give each new boundary, option, or abstraction a current purpose. Security, resource ownership, public contracts, and meaningful test isolation can justify a boundary with one implementation. Share duplicated knowledge without coupling unrelated domain rules.

Fix the shared cause when evidence supports it, and propagate required changes to callers, tests, fixtures, and contracts. Preserve supported behavior and trust-boundary checks.

Before writing a test, inspect what existing checks assert, including side effects on success and failure. For each plausible contract violation still missed, extend a suitable check or add a case that catches it. Reuse suitable fixtures. Name sufficient checks and skip redundant cases, including helper tests. Test through stable caller-visible interfaces with expectations from the contract, independent examples or trusted references, never the implementation. Keep distinct cases independently runnable with input and mismatch visible. Fakes help exercise slow, unreliable or rare paths but cannot verify real interfaces or configuration.

Establish changed behavior with risk-appropriate checks. Report what the final candidate's evidence establishes and what remains unverified, and list the decisions the request left open.
