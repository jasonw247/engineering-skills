# Rotating production database credentials (synthetic)

## Prerequisites

- Connect to the VPN.
- Make sure you have the `db-admin` role.

## Rotate the credentials

1. Check the production credential status:

   ```sh
   credctl status --env prod
   ```

   Continue only if the output shows `state: idle`.
   If it shows `state: rotating`, stop. Another rotation is in progress; do not start a second one.

2. Run a dry run:

   ```sh
   credctl rotate --env prod --dry-run
   ```

   The output must list exactly 3 services. If it lists more or fewer, stop and ask in #db-ops.

3. Start the rotation:

   ```sh
   credctl rotate --env prod
   ```

4. Wait for the rotation to finish.

   Do not rerun `credctl rotate --env prod` while waiting. This has caused a double rotation before.

   Check status with:

   ```sh
   credctl status --env prod
   ```

   The status normally returns to `state: idle` in under 5 minutes.
   If more than 15 minutes have passed since starting the rotation, page the on-call DBA.
   Continue only when the status returns to `state: idle`.

5. Restart `billing-worker`:

   ```sh
   svc restart billing-worker
   ```

   Only `billing-worker` needs a restart. The API reloads credentials automatically; leave it running.

## Roll back if needed

If something looks wrong after the rotation, choose the action based on the time since the rotation:

- **Within 60 minutes:** You can roll back with:

  ```sh
  credctl revert --env prod
  ```

- **After 60 minutes:** Escalate to the on-call DBA. The rollback command no longer works.
