# Payroll cutover (synthetic)

Plan the remaining steps to split a payout across banks and retire the single
bank field. The migration lead coordinates partners. Only the payroll duty
manager may halt this rollout. Release policy requires a halt on any difference
in per-bank allocations between approved instructions and a settlement preview.

The portal team verified the new API in production. Payroll runs new readers
and writers. Every payout still has one bank. All current payouts have been reconciled.
A legacy reader can only see one bank. A legacy writer updates just the old
field. Operations wants to allow splits tomorrow and drop the field on Friday.
