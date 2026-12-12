# Instructions for every session

This file is yours to edit. The setup tool creates it once and never changes it afterwards.

## Implementation

Choose the smallest complete solution to the original request. Inspect existing implementations, callers, and constraints before adding structure. Reuse repository facilities, suitable platform APIs, and installed dependencies; justify a new dependency by the complexity or risk it removes. Minimize maintenance obligations rather than line count.

Give each new boundary, option, or abstraction a current purpose. Security, resource ownership, public contracts, and meaningful test isolation can justify a boundary with one implementation. Share duplicated knowledge without coupling unrelated domain rules.

Fix the shared cause when evidence supports it, and propagate required changes to callers, tests, fixtures, and contracts. Preserve supported behavior and trust-boundary checks.

Before writing a test, inspect existing checks and reuse suitable fixtures. If existing checks suffice, name them and add nothing. For each uncovered risk, extend a suitable check or add a case that would fail on a plausible violation of the requirement. Test through a stable caller-visible interface. Derive expected results from the contract, an independently worked example or a trusted reference, never from the implementation under test. Keep distinct failure cases independently runnable and identify the input and mismatch. Use fakes for slow, unreliable or hard-to-trigger scenarios. A fake cannot verify the real interface or configuration. Skip helper tests when caller tests already catch the same faults.

Establish changed behavior with risk-appropriate checks. Report what the final candidate's evidence establishes and what remains unverified, and list the decisions the request left open.
