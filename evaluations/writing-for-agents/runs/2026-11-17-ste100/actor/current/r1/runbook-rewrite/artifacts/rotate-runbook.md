# Rotating production database credentials (synthetic)

Before starting, connect to the VPN and make sure you have the `db-admin` role.

1. **Check the current state.**

   ```sh
   credctl status --env prod
   ```

   Proceed only if the output shows `state: idle`. If it shows `state: rotating`, another rotation is in progress. Stop; do not start a second rotation.

2. **Run a dry run and check the service count.**

   ```sh
   credctl rotate --env prod --dry-run
   ```

   The output must list exactly **3 services**. If it lists more or fewer, stop and ask in #db-ops.

3. **Start the rotation.**

   ```sh
   credctl rotate --env prod
   ```

4. **Wait for the rotation to finish.**

   Check the status until it returns to `state: idle`:

   ```sh
   credctl status --env prod
   ```

   Rotation normally takes under 5 minutes. If more than 15 minutes have passed since starting the rotation and it has not returned to idle, page the on-call DBA.

   **Do not rerun the rotate command while waiting.** Doing so has caused a double rotation before.

5. **Restart the billing worker once the state is idle.**

   ```sh
   svc restart billing-worker
   ```

   Only `billing-worker` needs a restart. The API reloads credentials automatically; do not restart it.

## Rollback

If something looks wrong after the rotation, choose the action based on the time elapsed since the rotation:

- **Within 60 minutes:** you can roll back with:

  ```sh
  credctl revert --env prod
  ```

- **After 60 minutes:** escalate to the on-call DBA. The rollback command no longer works.
