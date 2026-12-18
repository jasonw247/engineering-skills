## File format
Segments end in .seg. Corrupt segments are quarantined.
## Notes
One region can replay without pausing others because offsets are regional. ADR-8 approved regional offsets for logs only.
## Background
Metrics retain a global offset. Regional replay needs an operator in the affected region.
