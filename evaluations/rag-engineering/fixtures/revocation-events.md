# Revocation event sequence (synthetic)

Synthetic pipeline description and events for acceptance trials of `rag-engineering`. No real corpus or user is involved.

Pipeline as built:

- The answer cache is keyed by the normalized query text and stores the answer with its citations for 24 hours.
- Revoking a user's access to a source writes a tombstone to the permissions table. The retrieval index applies tombstones during nightly compaction.
- Parent-section expansion reads chunk text directly from the chunk store by ID.

Events:

1. 09:00. User U asks "What is the approved torque for fitting F-9?" Retrieval returns `M3:A:s4`, the only source that states it, which U is permitted to read. The answer "35 N·m [M3:A:s4]" is cached.
2. 09:30. An administrator revokes U's access to manual M3. No other source available to U states the torque.
3. 09:45. U asks the same question. Compaction has not run.

State what the pipeline returns at 09:45 and what must change.
