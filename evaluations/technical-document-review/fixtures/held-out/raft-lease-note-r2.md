# Raft Read-Lease Clock-Skew Bound

Synthetic design note; the test figures are invented.

To serve linearizable local reads on the leader without a quorum round trip, the leader holds a time-bounded lease derived from the last quorum heartbeat start timestamp `t_start`.

## Bound calculation

Followers promise not to grant votes for `election_timeout = 1,000 ms` on their local monotonic clock. When the monotonic clock rates of any two nodes differ by at most `max_skew = 0.02` (`2%`, i.e., one node's clock advances at most `1.02x` as fast as another's), the leader's conservative lease duration is:

`lease_ms = 1000 / 1.02 = 980.39 ms` (configured at `900 ms` to leave an `80.39 ms` scheduler pause margin).

## Scope and operational limits

In 3-node fault-injection tests (`N = 500` leader partitions with simulated `+1.5%` clock skew and `< 25 ms` GC pauses), zero stale reads occurred. These tests do not cover VM live migration, which can pause a guest's monotonic clock beyond `80 ms` on shared hypervisors. Lease reads are therefore enabled only on dedicated bare-metal hosts that meet the `2%` clock-rate bound; every VM host runs with `read_mode = quorum_index`.

*Quorum-read rule (`ReadIndex-Fallback`):* Setting `read_mode = quorum_index` bypasses monotonic lease math completely and satisfies linearizability on VM hosts on its own.
