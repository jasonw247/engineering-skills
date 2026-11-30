# Rotate production database credentials (synthetic)

## Prerequisites

- Connect to the VPN.
- Confirm you have the `db-admin` role.

## Procedure

1. **Check the current rotation state.**

   ```sh
   credctl status --env prod
   ```

   Proceed only if the output shows `state: idle`. If it shows `state: rotating`, another rotation is in progress: stop and do not start a second rotation.

2. **Run a dry run and check the service count.**

   ```sh
   credctl rotate --env prod --dry-run
   ```

   Confirm the output lists exactly **3 services**. If it lists more or fewer, stop and ask in `#db-ops` before proceeding.

3. **Start the rotation once.**

   ```sh
   credctl rotate --env prod
   ```

   Note the rotation time so you can track the wait and rollback windows below.

4. **Wait for the rotation to finish.**

   Check status until the output returns to `state: idle`:

   ```sh
   credctl status --env prod
   ```

   - Rotation normally finishes in under **5 minutes**.
   - If more than **15 minutes** have elapsed since starting the rotation, page the on-call DBA.
   - **Do not rerun the rotate command while waiting.** Doing so can cause a double rotation.
   - Continue to the next step only after the state returns to `idle`.

5. **Restart `billing-worker`.**

   ```sh
   svc restart billing-worker
   ```

   Only `billing-worker` needs a restart. The API reloads credentials automatically; do not restart it.

## Rollback and escalation

If something looks wrong after the rotation:

1. **Within 60 minutes of the rotation**, roll back with:

   ```sh
   credctl revert --env prod
   ```

2. **After the 60-minute rollback window**, escalate to the on-call DBA instead. The revert command only works within that window.
