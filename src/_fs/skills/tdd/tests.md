# Good and Bad Tests

## Good Tests

**Integration-style**: Test through real interfaces, not mocks of internal parts.

```python
# Python — GOOD: Tests observable behavior
async def test_user_can_checkout_with_valid_cart():
    cart = create_cart()
    cart.add(product)
    result = await checkout(cart, payment_method)
    assert result.status == "confirmed"
```

```typescript
// TypeScript — GOOD: Tests observable behavior
test("user can checkout with valid cart", async () => {
  const cart = createCart();
  cart.add(product);
  const result = await checkout(cart, paymentMethod);
  expect(result.status).toBe("confirmed");
});
```

Characteristics:

- Tests behavior users/callers care about
- Uses public API only
- Survives internal refactors
- Describes WHAT, not HOW
- One logical assertion per test

## Bad Tests

**Implementation-detail tests**: Coupled to internal structure.

```python
# Python — BAD: Tests implementation details
async def test_checkout_calls_payment_service():
    with patch("app.payment.process") as mock_process:
        await checkout(cart, payment)
    mock_process.assert_called_once_with(cart.total)
```

```typescript
// TypeScript — BAD: Tests implementation details
test("checkout calls paymentService.process", async () => {
  const mockPayment = jest.mock(paymentService);
  await checkout(cart, payment);
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});
```

Red flags:

- Mocking internal collaborators
- Testing private methods
- Asserting on call counts/order
- Test breaks when refactoring without behavior change
- Test name describes HOW not WHAT

```python
# Python — BAD vs GOOD
async def test_create_user_saves_to_db():          # BAD: bypasses interface
    await create_user(name="Alice")
    row = await db.execute("SELECT * FROM users WHERE name = ?", ["Alice"])
    assert row is not None

async def test_create_user_makes_user_retrievable(): # GOOD: through interface
    user = await create_user(name="Alice")
    retrieved = await get_user(user.id)
    assert retrieved.name == "Alice"
```

```typescript
// TypeScript — BAD vs GOOD
test("createUser saves to database", async () => {  // BAD: bypasses interface
  await createUser({ name: "Alice" });
  const row = await db.query("SELECT * FROM users WHERE name = ?", ["Alice"]);
  expect(row).toBeDefined();
});

test("createUser makes user retrievable", async () => { // GOOD: through interface
  const user = await createUser({ name: "Alice" });
  const retrieved = await getUser(user.id);
  expect(retrieved.name).toBe("Alice");
});
```

**Tautological tests**: Expected value restates the implementation, so the test passes by construction.

```python
# Python — BAD vs GOOD
def test_calculate_total_sums_line_items():          # BAD: recomputes expected the way the code does
    items = [{"price": 10}, {"price": 5}]
    expected = sum(item["price"] for item in items)
    assert calculate_total(items) == expected

def test_calculate_total_sums_line_items():          # GOOD: independent, known literal
    assert calculate_total([{"price": 10}, {"price": 5}]) == 15
```

```typescript
// TypeScript — BAD vs GOOD
test("calculateTotal sums line items", () => {       // BAD: recomputes expected the way the code does
  const items = [{ price: 10 }, { price: 5 }];
  const expected = items.reduce((sum, i) => sum + i.price, 0);
  expect(calculateTotal(items)).toBe(expected);
});

test("calculateTotal sums line items", () => {       // GOOD: independent, known literal
  expect(calculateTotal([{ price: 10 }, { price: 5 }])).toBe(15);
});
```
