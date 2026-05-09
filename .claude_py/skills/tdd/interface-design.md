# Interface Design for Testability

Good interfaces make testing natural:

1. **Accept dependencies, don't create them**

   ```python
   # Testable
   async def process_order(order: Order, payment: PaymentClient) -> Receipt: ...

   # Hard to test
   async def process_order(order: Order) -> Receipt:
       gateway = StripeClient(settings.STRIPE_KEY)
   ```

2. **Return results, don't produce side effects**

   ```python
   # Testable
   def calculate_discount(cart: Cart) -> Discount: ...

   # Hard to test
   def apply_discount(cart: Cart) -> None:
       cart.total -= discount
   ```

3. **Small surface area**
   - Fewer methods = fewer tests needed
   - Fewer params = simpler test setup
