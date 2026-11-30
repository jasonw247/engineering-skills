# Rotate production database credentials (synthetic)

## Prerequisites

1. Connect to the VPN.
2. Confirm that you have the `db-admin` role.

## Check the status and dry run

1. Check the status:

   ```sh
   credctl status --env prod
   ```

2. Confirm that the output shows `state: idle`.
   - If the output shows `state: rotating`, stop. Another rotation is in progress.
   - If the output does not show `state: idle`, do not continue.

3. Run the dry run:

   ```sh
   credctl rotate --env prod --dry-run
   ```

4. Confirm that the dry run lists exactly 3 services.
   - If it lists more or fewer services, stop. Ask for help in `#db-ops` before you continue.

## Rotate the credentials

**Warning: Do not repeat the rotation command while a rotation is in progress. A repeated command can cause a double rotation.**

1. Start the rotation:

   ```sh
   credctl rotate --env prod
   ```

2. Check the status repeatedly during the rotation:

   ```sh
   credctl status --env prod
   ```

   The rotation usually takes less than 5 minutes.

   If the rotation takes more than 15 minutes, page the on-call DBA.

3. After the status shows `state: idle`, restart `billing-worker`:

   ```sh
   svc restart billing-worker
   ```

   The API reloads credentials automatically. Do not restart the API.

## Revert the rotation if a problem occurs

The revert command works only within 60 minutes of the rotation.

1. If a problem occurs after the rotation, check the time since the rotation.
2. If the 60-minute limit has passed, escalate to the on-call DBA.
3. If you are within the 60-minute limit, revert the rotation:

   ```sh
   credctl revert --env prod
   ```
