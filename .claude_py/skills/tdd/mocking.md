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

At system boundaries, design interfaces that are easy to mock:

**1. Use dependency injection**

Pass external dependencies in rather than creating them internally:

```python
# Easy to mock
async def process_payment(order: Order, payment_client: PaymentClient) -> Receipt:
    return await payment_client.charge(order.total)

# Hard to mock
async def process_payment(order: Order) -> Receipt:
    client = StripeClient(settings.STRIPE_KEY)
    return await client.charge(order.total)
```

**2. Use Protocol for boundary interfaces**

```python
from typing import Protocol
from decimal import Decimal

class PaymentClient(Protocol):
    async def charge(self, amount: Decimal) -> Receipt: ...

# Stub in tests — no patch() needed
class FakePaymentClient:
    async def charge(self, amount: Decimal) -> Receipt:
        return Receipt(id="test-123", status="confirmed")
```

**3. Use pytest fixtures for injection**

```python
@pytest.fixture
def payment_client() -> PaymentClient:
    return FakePaymentClient()

async def test_checkout_confirms_order(payment_client: PaymentClient):
    result = await checkout(cart, payment_client)
    assert result.status == "confirmed"
```

The Protocol + fixture approach means:

- Each fake returns one specific shape
- No `patch()` strings that break on rename
- Type safety per boundary
- Easier to see which dependencies a test exercises
