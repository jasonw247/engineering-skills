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
   If it shows `state: rotating`, stop. Another rotation is in progress; do not start a second rotation.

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

4. Do not rerun `credctl rotate --env prod` while waiting. Rerunning it has caused a double rotation before.
   Check the status until it returns to `state: idle`:

   ```sh
   credctl status --env prod
   ```

   The rotation normally takes under 5 minutes.
   If more than 15 minutes have passed, page the on-call DBA.
   Continue to the next step only when the status is `state: idle`.

5. Restart `billing-worker`:

   ```sh
   svc restart billing-worker
   ```

   Only `billing-worker` needs a restart. The API reloads credentials automatically; leave it running.

## Roll back if something looks wrong

If something looks wrong after the rotation, choose the action based on the time since the rotation:

- **Within 60 minutes:** roll back with:

  ```sh
  credctl revert --env prod
  ```

- **After 60 minutes:** escalate to the on-call DBA. The rollback command no longer works.
