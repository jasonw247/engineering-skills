# Rotate production database credentials (synthetic)

## Prerequisites

- Connect to the VPN.
- Make sure you have the `db-admin` role.

## Rotation steps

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

   Check that the output lists exactly **3 services**.
   If it lists more or fewer services, stop and ask in `#db-ops` before you continue.

3. Start the rotation:

   ```sh
   credctl rotate --env prod
   ```

   **Do not run this command again while you wait.** A repeat can cause a double rotation.

4. Check the state until it returns to `state: idle`:

   ```sh
   credctl status --env prod
   ```

   The rotation normally takes less than 5 minutes.
   If it takes more than **15 minutes**, page the on-call DBA.
   Do not continue to the next step until the state is `state: idle`.

5. Restart `billing-worker`:

   ```sh
   svc restart billing-worker
   ```

   Only `billing-worker` needs a restart.
   The API reloads credentials automatically. Do not restart it.

## Rollback

If you find a problem after the rotation:

1. Check how much time has passed since the rotation.
2. Within **60 minutes** of the rotation, roll back with:

   ```sh
   credctl revert --env prod
   ```

3. After the 60-minute window, escalate to the on-call DBA. The rollback command no longer works.
