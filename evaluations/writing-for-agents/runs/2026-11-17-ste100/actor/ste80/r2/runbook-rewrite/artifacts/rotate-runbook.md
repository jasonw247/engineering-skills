# Rotating production database credentials (synthetic)

## Prerequisites

- Connect to the VPN.
- Make sure you have the `db-admin` role.

## Rotation procedure

1. Check the current state:

   ```sh
   credctl status --env prod
   ```

   Continue only if the output shows `state: idle`.
   If it shows `state: rotating`, another rotation is in progress. Stop. Do not start a second rotation.

2. Run a dry run:

   ```sh
   credctl rotate --env prod --dry-run
   ```

   Confirm that the output lists exactly 3 services.
   If it lists more or fewer services, stop and ask in #db-ops.

3. Start the rotation:

   ```sh
   credctl rotate --env prod
   ```

4. Check the status until it returns to `state: idle`:

   ```sh
   credctl status --env prod
   ```

   The rotation normally takes less than 5 minutes.
   If it takes more than 15 minutes, page the on-call DBA.
   Do not run the rotation command again while you wait. This can cause a double rotation.
   Continue to the next step only when the state is `idle`.

5. Restart `billing-worker`:

   ```sh
   svc restart billing-worker
   ```

   Only `billing-worker` needs a restart.
   The API reloads credentials automatically. Do not restart it.

## Rollback

If something looks wrong after the rotation, use the time since the rotation to choose the next action:

- Within 60 minutes of the rotation, roll back with:

  ```sh
  credctl revert --env prod
  ```

- After 60 minutes, escalate to the on-call DBA. The rollback command no longer works.
