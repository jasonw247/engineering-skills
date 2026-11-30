# Rotate production database credentials (synthetic)

## Before you start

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

   Confirm that the output lists exactly **3 services**.
   If it lists more or fewer services, stop and ask in `#db-ops`.

3. Start the rotation:

   ```sh
   credctl rotate --env prod
   ```

4. Check the status until it returns to `state: idle`:

   ```sh
   credctl status --env prod
   ```

   The rotation normally takes less than 5 minutes.
   If it takes more than **15 minutes**, page the on-call DBA.

   **Do not run the rotate command again while you wait.** This can cause a double rotation.

5. After the state returns to `state: idle`, restart `billing-worker`:

   ```sh
   svc restart billing-worker
   ```

   Only `billing-worker` needs a restart. The API reloads credentials automatically. Do not restart the API.

## Rollback

If you find a problem after the rotation:

1. Check whether you are still within **60 minutes of the rotation**.
2. Within that window, you can roll back with:

   ```sh
   credctl revert --env prod
   ```

3. After that window, escalate to the on-call DBA. The rollback command no longer works.
