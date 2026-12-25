# Partner register A (synthetic)

Two weeks of portal traffic show zero old reads. Both independent rollback
switches are enabled. New writers mirror single-bank payouts to the old field.
There is no reverse replication. Two more clients have access.

- Tax Ops owns the quarterly auditor feed. Its last run used the single-bank field before
  cutover. A production-equivalent sandbox can replay the feed with synthetic payouts.
- A disaster recovery client still has credentials. It last ran two years ago.
  The team in the directory has disbanded. The restore procedure is unavailable.
