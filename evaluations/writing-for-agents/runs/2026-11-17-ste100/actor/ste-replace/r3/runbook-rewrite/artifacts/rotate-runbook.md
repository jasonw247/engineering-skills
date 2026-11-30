# Rotate production database credentials (synthetic)

## Prepare

1. Connect to the VPN.
2. Confirm that you have the `db-admin` role.
3. Check the current state:

   ```sh
   credctl status --env prod
   ```

4. If the state is `state: rotating`, stop. Another rotation is in progress.
5. Continue only if the state is `state: idle`.

## Rotate the credentials

1. Run the dry run:

   ```sh
   credctl rotate --env prod --dry-run
   ```

2. Check that the dry run lists exactly 3 services.
3. If the dry run lists more or fewer than 3 services, stop.
4. If you stopped because of the service count, ask for help in `#db-ops`.
5. If the dry run lists exactly 3 services, start the rotation:

   ```sh
   credctl rotate --env prod
   ```

**Warning: Do not repeat the rotation command before the rotation completes. This can cause a second rotation.**

6. Check the rotation state:

   ```sh
   credctl status --env prod
   ```

   The rotation usually completes in less than 5 minutes.

7. If the rotation remains incomplete after 15 minutes, page the on-call DBA.
8. If the state is not `state: idle`, repeat steps 6 and 7.
9. After the state returns to `state: idle`, restart `billing-worker`:

   ```sh
   svc restart billing-worker
   ```

   The API reloads credentials automatically.

10. Do not restart the API.

## Revert the rotation if a problem occurs

**Caution: Revert only within 60 minutes of the rotation. The revert command does not work after this period.**

1. If a problem occurs within 60 minutes of the rotation, revert the rotation:

   ```sh
   credctl revert --env prod
   ```

2. If more than 60 minutes have passed since the rotation, escalate the problem to the on-call DBA.
