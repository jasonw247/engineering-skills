# Boundary Doubles and Mocking

Place test doubles at **external system boundaries**:
- Third-party HTTP APIs (payments, email, identity providers)
- Clocks, timers, and random number generators
- External queues or object stores
- Databases or filesystems only when real local/in-memory instances are impractical or when injecting I/O faults

Avoid mocking internal functions or classes inside the same module boundary to assert call choreography. When injecting a fake to simulate timeouts, permission denials, or disk-full errors, assert the caller-visible recovery or error result, and preserve any existing integration coverage of the real adapter.

## Keeping boundaries easy to fake

Use the repository's existing boundary seams first; introduce injection parameters only when an ownership or testability boundary genuinely needs them.

### 1. Pass external clients explicitly

```typescript
// Testable without global monkey-patching
function processPayment(order, paymentClient) {
  return paymentClient.charge(order.total);
}

// Hardwires credentials and network I/O inside business logic
function processPayment(order) {
  const client = new StripeClient(process.env.STRIPE_KEY);
  return client.charge(order.total);
}
```

### 2. Prefer domain-operation clients over raw URL fetchers

When wrapping an external service, one typed method per operation lets the compiler check a fake against the real client's signatures (avoid adding thin wrappers around internal functions that have no external boundary):

```typescript
// GOOD: the fake must match each operation's argument and return types
interface UserDirectory {
  getUser(id: string): Promise<User>;
  createOrder(order: NewOrder): Promise<Order>;
}

const fakeDirectory: UserDirectory = {
  getUser: async (id) => ({ id, name: "Alice" }),
  createOrder: async (order) => ({ id: "order-1", ...order }),
};

// AWKWARD: the signature requires Promise<Response> but does not specify the decoded payload type for each endpoint
interface Api {
  fetch(endpoint: string, options?: RequestInit): Promise<Response>;
}
```
