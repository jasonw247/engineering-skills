# Rotating production database credentials (synthetic)

## Prerequisites

- Connect to the VPN.
- Ensure you have the `db-admin` role.

## Rotation procedure

### 1. Check the current state

Run:

```sh
credctl status --env prod
```

Proceed only when the output shows `state: idle`. If it shows `state: rotating`, another rotation is in progress. Stop; do not start a second rotation.

### 2. Run a dry run

```sh
credctl rotate --env prod --dry-run
```

Confirm that the output lists exactly **3 services**. If it lists more or fewer, stop and ask in #db-ops before proceeding.

### 3. Rotate the credentials

```sh
credctl rotate --env prod
```

### 4. Wait for the rotation to finish

Check the status until it returns to `state: idle`:

```sh
credctl status --env prod
```

The rotation normally finishes in under 5 minutes. If more than 15 minutes have elapsed, page the on-call DBA.

**Do not rerun `credctl rotate --env prod` while waiting.** Rerunning it has caused a double rotation before.

### 5. Restart the billing worker

Once the status returns to `state: idle`, run:

```sh
svc restart billing-worker
```

Only `billing-worker` needs a restart. The API reloads credentials automatically; leave it running.

## Rollback if problems occur

If something looks wrong after the rotation, you can roll back **within 60 minutes of the rotation**:

```sh
credctl revert --env prod
```

After that window, escalate to the on-call DBA instead of attempting a rollback.
