---
name: event-driven-arch
description: Event-driven architecture - messaging, pub/sub, event sourcing, async processing. Use for distributed systems.
---

# Event-Driven Architecture

## Messaging Patterns
- **Pub/Sub**: Publishers don't know subscribers (loose coupling)
- **Point-to-point**: Direct message queues for specific consumers
- **Request/Reply**: Async request with correlation ID for response
- **Event streaming**: Kafka, Redis Streams for event logs

## Event Design
- **Event naming**: Past tense (`UserCreated`, `OrderProcessed`)
- **Pydantic models**: Type-safe event schemas
- **Versioning**: Include schema version in events
- **Metadata**: timestamp, event_id, correlation_id, causation_id
- **Idempotency**: Events should be idempotent or include idempotency key

Example:
```python
class UserCreatedEvent(BaseModel):
    event_id: str
    event_type: Literal["UserCreated"]
    schema_version: str = "1.0"
    timestamp: datetime
    user_id: int
    email: str
    correlation_id: str | None = None
```

## Message Brokers
- **RabbitMQ**: Complex routing, AMQP protocol
- **Redis**: Simple pub/sub, streams for persistence
- **Kafka**: High-throughput, event sourcing, replay
- **NATS**: Lightweight, high-performance, simple

## Async Processing
- **Background tasks**: FastAPI BackgroundTasks for simple cases
- **Worker pools**: Celery, arq, dramatiq for complex jobs
- **Async/await**: Use async throughout for I/O operations
- **Concurrency**: asyncio.gather, TaskGroup for parallel ops

## Event Handlers
- **Handler registration**: Decorator or registry pattern
- **Error handling**: Dead letter queues, retry logic
- **Idempotency**: Check if event already processed
- **Ordering**: Handle out-of-order events if critical
- **Transactions**: Outbox pattern for transactional messaging

Example:
```python
@event_handler("UserCreated")
async def handle_user_created(event: UserCreatedEvent):
    try:
        await send_welcome_email(event.email)
    except Exception as e:
        logger.error(f"Failed to handle event: {e}", extra={
            "event_id": event.event_id,
            "correlation_id": event.correlation_id
        })
        raise  # Retry via broker
```

## Event Sourcing
- **Event store**: Append-only log of events
- **Projections**: Build read models from events
- **Snapshots**: For performance with long event streams
- **Replay**: Ability to rebuild state from events

## Reliability Patterns
- **At-least-once**: Default, requires idempotency
- **Exactly-once**: Complex, use when critical
- **Circuit breaker**: Fail fast when downstream unavailable
- **Retry with backoff**: Exponential backoff for transient failures
- **Dead letter queue**: Failed messages for manual review

## Monitoring
- **Message lag**: Track queue depth, processing delay
- **Processing time**: Monitor handler execution time
- **Error rates**: Track failures by event type
- **Tracing**: Distributed tracing with correlation IDs

## Testing
- **In-memory broker**: Test without real broker
- **Event fixtures**: Reusable test events
- **Handler testing**: Test handlers in isolation
- **Integration tests**: Test full event flow
- **Chaos testing**: Test failure scenarios
