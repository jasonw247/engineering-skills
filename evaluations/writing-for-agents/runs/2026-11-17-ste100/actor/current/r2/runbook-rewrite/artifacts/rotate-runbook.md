# Rotating production database credentials (synthetic)

## Prerequisites

- Connect to the VPN.
- Ensure you have the `db-admin` role.

## Rotate the credentials

1. **Check the current state.**

   ```sh
   credctl status --env prod
   ```

   Continue only if the output shows `state: idle`. If it shows `state: rotating`, another rotation is in progress. Stop; do not start a second rotation.

2. **Run a dry run.**

   ```sh
   credctl rotate --env prod --dry-run
   ```

   Confirm that the output lists exactly 3 services. If it lists more or fewer, stop and ask in #db-ops.

3. **Start the rotation.**

   ```sh
   credctl rotate --env prod
   ```

4. **Wait for the rotation to finish.**

   Check the status until it returns to `state: idle`:

   ```sh
   credctl status --env prod
   ```

   The rotation normally takes under 5 minutes. If more than 15 minutes have elapsed, page the on-call DBA.

   **Do not rerun the rotate command while waiting.** Doing so has caused a double rotation before.

5. **Restart billing-worker after the state returns to idle.**

   ```sh
   svc restart billing-worker
   ```

   Only billing-worker needs a restart. Leave the API alone; it reloads credentials automatically.

## Roll back if something looks wrong afterward

- **Within 60 minutes of the rotation:** roll back with:

  ```sh
  credctl revert --env prod
  ```

- **After 60 minutes:** escalate to the on-call DBA. The revert command no longer works.
