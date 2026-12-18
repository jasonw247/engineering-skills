# Reserve inventory during checkout

Synthetic example. All contracts and team assignments below are illustrative proposals awaiting approval.

## Approve a sandbox trial, with production sales excluded

Checkout currently learns about stock shortages after payment. The proposal tests whether a temporary hold can expose a shortage before payment. Ask the Commerce Council to authorize a sandbox integration only. A hold can expire while payment is pending. Production use depends on a separate settlement design.

## Checkout would hold stock before starting payment

Today Checkout reads a stock count that another buyer can change. Under the proposal, Inventory checks and reserves stock atomically in its own store. A cache-only check was cheaper to integrate in the design team's estimate, but could still return a stale count. The trial tests contention. It does not move money.

1. Checkout asks Inventory to hold the last unit. Inventory records the hold before responding.
2. A competing request with a different key before expiry sees no free stock. Checkout shows unavailability.
3. After expiry Inventory releases the unit. A fresh request can reserve it. A lost response follows the replay rule below.

## Proposed v1 contract · Create a hold

Illustrative, unapproved exchange. Inventory would authenticate the service identity and require permission for the merchant in the path.

```http
POST /v1/merchants/m7/holds HTTP/1.1
Host: inventory.example
Content-Type: application/json
Idempotency-Key: cart-42-attempt-1
Content-Length: 26

{"sku":"S-9","quantity":1}
```

```http
HTTP/1.1 201 Created
Location: /v1/merchants/m7/holds/h8
Request-Id: r92
Content-Type: application/json
Content-Length: 50

{"holdId":"h8","expiresAt":"2026-06-01T12:05:00Z"}
```

The trial requires a nonempty SKU string and positive integer quantity. Success returns a string ID and UTC expiry five minutes after creation. Every response includes a Request-Id header for tracing. Insufficient stock returns `409 {"code":"OUT_OF_STOCK"}` without creating a hold.

For ten minutes from first receipt, Inventory would replay the original completed result for an identical request keyed by caller, merchant and idempotency key. Reusing that key with a changed payload during retention after completion returns `409 {"code":"KEY_REUSED"}`. After a timeout Checkout may retry once with the same payload and key within one minute of the original send. A replay can describe an expired hold. Checkout must check expiry before proceeding. Behavior during an in-flight duplicate remains open and blocks retry testing.

## Inventory would run the service and Checkout would validate contention

| Proposed owner | Obligation and handoff |
| --- | --- |
| Inventory | Build, operate and support v1. Own schema compatibility. Supply sandbox access and traces keyed by request ID and, on success, hold ID. |
| Checkout | Build the client, surface conflicts and run the test after access is granted. Escalate unexpected conflicts to Inventory with the request ID returned in the response headers. |
| Commerce Council | Decide trial scope. Revisit production only after settlement review. |

## The trial must exclude double allocation

| Deliverable and outcome | Accountable | Gate | Window and status | Exit evidence |
| --- | --- | --- | --- | --- |
| Sandbox contract for client testing | Inventory | Council approval | Undated, proposed | One success and one conflict trace match v1 |
| Concurrent checkout test for overselling | Checkout | Sandbox access | Undated, proposed | Exactly one hold succeeds in each of 100 paired races for one unit with distinct keys before expiry |

Inventory would count conflicts and expired holds and correlate client reports with server traces. A double allocation stops the trial. Passing the test cannot establish correctness under every schedule.

Inventory must specify how simultaneous duplicates behave before Checkout tests retries. The settlement owner is unknown. Expiry during payment could leave a paid order without stock. Payments remain disabled throughout this trial.
