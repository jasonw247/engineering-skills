# Rotating production database credentials (synthetic)

## Prerequisites

- Connect to the VPN.
- Ensure you have the `db-admin` role.

## Rotation procedure

### 1. Check the current state

```sh
credctl status --env prod
```

- Continue only if the output shows `state: idle`.
- If it shows `state: rotating`, stop. Another rotation is in progress; do not start a second one.

### 2. Run a dry run

```sh
credctl rotate --env prod --dry-run
```

Confirm that the output lists **exactly 3 services**. If it lists more or fewer, stop and ask in `#db-ops` before proceeding.

### 3. Start the rotation

```sh
credctl rotate --env prod
```

Note the time so you can track the wait and the rollback window.

### 4. Wait for the rotation to finish

Check the status until it returns to `state: idle`:

```sh
credctl status --env prod
```

- Rotation normally finishes in under 5 minutes.
- If more than 15 minutes have elapsed, page the on-call DBA.
- **Do not rerun the rotate command while waiting.** Doing so has caused a double rotation.
- Proceed to the worker restart only after the state returns to `idle`.

### 5. Restart the billing worker

```sh
svc restart billing-worker
```

Only `billing-worker` needs a restart. The API reloads credentials automatically; leave it running.

## Rollback and escalation

If something looks wrong after the rotation:

- **Within 60 minutes of the rotation:** roll back with:

  ```sh
  credctl revert --env prod
  ```

- **After the 60-minute window:** escalate to the on-call DBA. The revert command no longer works.
