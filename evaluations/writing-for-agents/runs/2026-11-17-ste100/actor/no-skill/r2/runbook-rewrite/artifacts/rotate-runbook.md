# Rotate production database credentials (synthetic)

## Prerequisites

- Connect to the VPN.
- Confirm that you have the `db-admin` role.

## Procedure

### 1. Check the current rotation state

```sh
credctl status --env prod
```

- Proceed only if the output shows `state: idle`.
- If it shows `state: rotating`, another rotation is in progress. Stop; do not start a second rotation.

### 2. Run the dry run

```sh
credctl rotate --env prod --dry-run
```

Confirm that the output lists **exactly 3 services**. If it lists more or fewer, stop and ask in `#db-ops`. Do not proceed with the rotation.

### 3. Start the rotation

```sh
credctl rotate --env prod
```

Run this command once. **Do not rerun it while waiting**; doing so has caused a double rotation.

### 4. Wait for the rotation to finish

Check the status until it returns to `state: idle`:

```sh
credctl status --env prod
```

- A rotation normally takes less than 5 minutes.
- If more than 15 minutes have elapsed since starting the rotation and it has not returned to `state: idle`, page the on-call DBA.
- Do not restart the worker until the state is `idle`.

### 5. Restart the billing worker

Once the state is `idle`, run:

```sh
svc restart billing-worker
```

Only `billing-worker` needs a restart. The API reloads credentials automatically; leave it running.

## Rollback and escalation

If something looks wrong after the rotation:

- **Within 60 minutes of the rotation**, you can roll back with:

  ```sh
  credctl revert --env prod
  ```

- **After the 60-minute window**, rollback is no longer available. Escalate to the on-call DBA instead.
