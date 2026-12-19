# ADR-12 · Keep snapshots regional

Accepted 2026-02-03 by Data Council.

## Context
Residency policy P4 prohibits cross-region snapshot copies.

## Decision
Store each snapshot in its source region. Storage operates the regional stores.

## Consequence
A regional outage delays restore until that region recovers.
