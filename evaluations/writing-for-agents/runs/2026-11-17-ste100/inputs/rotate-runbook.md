# Rotating production database credentials (synthetic)

So basically this is how we've been doing the prod credential rotation lately, it's evolved a bit over time. You'll need to be on the VPN and you need the `db-admin` role or none of this works. First thing is to look at `credctl status --env prod` and you want it to say `state: idle`. Then you do a dry run with `credctl rotate --env prod --dry-run` and eyeball that it lists exactly 3 services (if it's more or fewer something is off and you should stop and ask in #db-ops). After that run the real thing, `credctl rotate --env prod`. Oh, and if status said `state: rotating` at the start, that means someone else's rotation is in flight, so don't start a second one, just stop.

Then you wait for `credctl status --env prod` to go back to `state: idle`. Normally that's under 5 minutes. If it's been more than 15 minutes, page the on-call DBA. Whatever you do, do not rerun the rotate command while waiting, that has caused a double rotation before.

Once it's idle you restart the workers with `svc restart billing-worker`. Only billing-worker needs it; the API reloads credentials on its own so leave it alone.

If something looks wrong afterwards you can roll back with `credctl revert --env prod`, but that only works within 60 minutes of the rotation. After that, escalate to the on-call DBA instead.
