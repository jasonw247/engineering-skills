# Synthetic change: reverse the lock order between the scheduler and the store

Synthetic input for acceptance trials of `change-sequencing`.

Today every code path that needs both locks takes `store.mu` first and then `scheduler.mu`. A priority-inversion fix requires the opposite order: `scheduler.mu` first, then `store.mu`.

The pull request is about 1,100 changed lines:

- `scheduler/` (owned by the scheduling team): 9 call sites switch to the new order, about 380 lines.
- `store/` (owned by the storage team): 11 call sites switch to the new order, about 420 lines.
- `scheduler/` and `store/`: rename the helper `withBoth` to `withSchedulerThenStore`, about 200 lines, mechanical.
- `internal/locktest/`: a new lock-order assertion used by both packages' tests, about 100 lines.

Both packages ship in one binary. Any build in which one package takes the locks in the old order and the other in the new order can deadlock under load; there is no flag or dual mode for a lock order.

Proposed by the author: one pull request per owning team, `scheduler/` first and `store/` a week later, so that each team reviews only its own directory.
