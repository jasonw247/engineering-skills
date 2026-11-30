# Rotating production database credentials (synthetic)

## Prerequisites

Connect to the VPN and confirm that you have the `db-admin` role before you begin.

## Rotate the credentials

1. Check the production rotation status:

   ```sh
   credctl status --env prod
   ```

   Continue only if the output shows `state: idle`.
   If it shows `state: rotating`, stop. Another rotation is in progress; do not start a second rotation.

2. Run a dry run:

   ```sh
   credctl rotate --env prod --dry-run
   ```

3. Check that the dry run lists exactly 3 services.

   If it lists more or fewer services, stop and ask in #db-ops. Do not proceed with the rotation.

4. Start the production rotation:

   ```sh
   credctl rotate --env prod
   ```

   Do not rerun `credctl rotate --env prod` while waiting. This has caused a double rotation before.

5. Wait for the rotation to finish, checking the status with:

   ```sh
   credctl status --env prod
   ```

   The status normally returns to `state: idle` in under 5 minutes.
   If more than 15 minutes have passed since the rotation started, page the on-call DBA.
   Continue to the next step only when the status returns to `state: idle`.

6. Restart `billing-worker`:

   ```sh
   svc restart billing-worker
   ```

   Only `billing-worker` needs a restart. The API reloads credentials automatically; leave it running.

## Roll back if something looks wrong afterward

- Within 60 minutes of the rotation, you can roll back with:

  ```sh
  credctl revert --env prod
  ```

- After that window, escalate to the on-call DBA instead.
