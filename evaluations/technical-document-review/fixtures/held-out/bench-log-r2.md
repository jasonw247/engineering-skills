# Lab Record: Replication Runs R1 and R2

Synthetic lab record; all figures are invented.

- **Bench-R1 (Baseline):**
  - Config: `wal_compression = off`, `synchronous_commit = remote_write`.
  - Durability: zero committed transactions lost on single-node primary crash once standby acknowledges write.
  - Population: all `5,000` active tenants, including nightly bulk-import batches (`> 10,000` rows/tx).
  - Observed apply lag: `p50 = 18 ms`, `p99 = 420 ms`.

- **Bench-R2 (Candidate):**
  - Config: `wal_compression = lz4`, `synchronous_commit = local`.
  - Durability note: with `synchronous_commit = local` a commit is acknowledged after the local flush without waiting for the standby, so a primary failover can lose acknowledged transactions the standby has not received. In the one R2 failover drill the lost window was `150 ms`; this is an observation from that drill, not a bound.
  - Population: interactive tenants only (`4,820` tenants); bulk-import transactions (`> 10,000` rows/tx) were routed to a separate staging queue and excluded from R2 lag histograms.
  - Observed apply lag (interactive slice): `p50 = 15 ms`, `p99 = 210 ms`.
  - Network counter (primary replication NIC `tx_bytes`, binary units): peak `160 MiB/s` (`167.77 MB/s`, `1.342 Gbps`).
  - Archive counter (object-store bytes written by the WAL archiver, compressed, binary units): 30-day sustained average `20 MiB/s` (`20.97 MB/s`), totaling `50,625 GiB` (`54.36 TB` decimal / `49.44 TiB` binary) over `2,592,000` seconds.

- **Maint-Bypass (Self-contained maintenance exception):**
  - Applies exclusively during declared offline replica-reseed windows where all logical consumers are torn down and re-initialized from a fresh post-maintenance base backup. Setting `max_slot_wal_keep_size = 0` and dropping logical slots is complete policy for this window without citing standard online retention tiers.
