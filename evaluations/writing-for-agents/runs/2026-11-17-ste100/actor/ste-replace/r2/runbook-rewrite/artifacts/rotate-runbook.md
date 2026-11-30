# Rotate production database credentials (synthetic)

## Prepare

1. Connect to the VPN.
2. Verify that you have the `db-admin` role.

## Rotate the credentials

3. Check the status:

   ```sh
   credctl status --env prod
   ```

   Continue only if the result shows `state: idle`.
   If the result shows `state: rotating`, stop.
   Another rotation is in progress.
   Do not start a second rotation.

4. Run the dry run:

   ```sh
   credctl rotate --env prod --dry-run
   ```

   Verify that the result lists exactly 3 services.
   If the result lists more or fewer services, stop.
   Ask for help in `#db-ops`.

5. Start the rotation:

   ```sh
   credctl rotate --env prod
   ```

   **Warning:** Do not repeat the rotation command before the rotation completes.
   A repeated command can cause a second rotation.

6. Repeat the status command until the result shows `state: idle`:

   ```sh
   credctl status --env prod
   ```

   The rotation usually completes in less than 5 minutes.
   If the rotation takes more than 15 minutes, page the on-call DBA.

7. After the result shows `state: idle`, restart only `billing-worker`:

   ```sh
   svc restart billing-worker
   ```

   The API reloads credentials automatically.
   Do not restart the API.

## If a problem occurs after the rotation

1. If the rotation occurred within the past 60 minutes, revert the rotation:

   ```sh
   credctl revert --env prod
   ```

2. If more than 60 minutes have passed since the rotation, contact the on-call DBA for help.
   The revert command works only within 60 minutes of the rotation.
