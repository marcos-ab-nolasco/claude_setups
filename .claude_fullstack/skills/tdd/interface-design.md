# Interface Design for Testability

Good interfaces make testing natural:

1. **Accept dependencies, don't create them**

   ```python
   # Python — Testable
   async def process_order(order: Order, payment: PaymentClient) -> Receipt: ...

   # Python — Hard to test
   async def process_order(order: Order) -> Receipt:
       gateway = StripeClient(settings.STRIPE_KEY)
   ```

   ```typescript
   // TypeScript — Testable
   function processOrder(order: Order, paymentGateway: PaymentClient): Promise<Receipt> {}

   // TypeScript — Hard to test
   function processOrder(order: Order): Promise<Receipt> {
     const gateway = new StripeGateway();
   }
   ```

2. **Return results, don't produce side effects**

   ```python
   # Python — Testable
   def calculate_discount(cart: Cart) -> Discount: ...

   # Python — Hard to test
   def apply_discount(cart: Cart) -> None:
       cart.total -= discount
   ```

   ```typescript
   // TypeScript — Testable
   function calculateDiscount(cart: Cart): Discount {}

   // TypeScript — Hard to test
   function applyDiscount(cart: Cart): void {
     cart.total -= discount;
   }
   ```

3. **Small surface area**
   - Fewer methods = fewer tests needed
   - Fewer params = simpler test setup
