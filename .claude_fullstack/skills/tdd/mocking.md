# When to Mock

Mock at **system boundaries** only:

- External APIs (payment, email, etc.)
- Databases (sometimes — prefer test DB)
- Time/randomness
- File system (sometimes)

Don't mock:

- Your own classes/modules
- Internal collaborators
- Anything you control

## Designing for Mockability

**1. Use dependency injection**

```python
# Python — Easy to mock
async def process_payment(order: Order, payment_client: PaymentClient) -> Receipt:
    return await payment_client.charge(order.total)

# Python — Hard to mock
async def process_payment(order: Order) -> Receipt:
    client = StripeClient(settings.STRIPE_KEY)
    return await client.charge(order.total)
```

```typescript
// TypeScript — Easy to mock
function processPayment(order: Order, paymentClient: PaymentClient): Promise<Receipt> {
  return paymentClient.charge(order.total);
}

// TypeScript — Hard to mock
function processPayment(order: Order): Promise<Receipt> {
  const client = new StripeClient(process.env.STRIPE_KEY);
  return client.charge(order.total);
}
```

**2. Define boundary interfaces**

```python
# Python — Protocol + fake
class PaymentClient(Protocol):
    async def charge(self, amount: Decimal) -> Receipt: ...

class FakePaymentClient:
    async def charge(self, amount: Decimal) -> Receipt:
        return Receipt(id="test-123", status="confirmed")

@pytest.fixture
def payment_client() -> PaymentClient:
    return FakePaymentClient()
```

```typescript
// TypeScript — Interface + mock
interface PaymentClient {
  charge(amount: number): Promise<Receipt>;
}

const fakePaymentClient: PaymentClient = {
  charge: async () => ({ id: "test-123", status: "confirmed" }),
};
```

Each fake returns one specific shape. No `patch()` strings or conditional mock logic.
