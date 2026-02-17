---
name: fastapi-patterns
description: FastAPI best practices - routers, dependencies, middleware, validation, testing. Use for API development.
---

# FastAPI Patterns

## API Structure
- **Routers**: Group related endpoints, prefix paths
- **Dependencies**: Use `Depends()` for auth, DB, services
- **Lifespan**: Use lifespan context for startup/shutdown
- **Versioning**: Path-based (`/api/v1/`) or header-based

## Request/Response Models
- **Pydantic models**: All request/response bodies
- **Validation**: Use Pydantic validators, Field constraints
- **Response models**: Explicit `response_model` in decorators
- **Status codes**: Use appropriate HTTP status codes

## Dependency Injection
- **Database**: Yield DB sessions in dependency
- **Auth**: Dependency for current user extraction
- **Services**: Inject service layer via dependencies
- **Configuration**: Settings as dependency

Example:
```python
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session

@app.get("/users/{user_id}")
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db)
) -> UserResponse:
    ...
```

## Error Handling
- **HTTPException**: For client errors (4xx)
- **Exception handlers**: Custom handlers for app exceptions
- **Validation errors**: Let Pydantic handle, customize if needed
- **Logging**: Log server errors with context

## Security
- **Input validation**: Pydantic models with constraints
- **SQL injection**: Use SQLAlchemy/async ORM (never raw SQL)
- **CORS**: Configure properly, not `allow_origins=["*"]` in prod
- **Auth**: JWT tokens, OAuth2, proper password hashing
- **Rate limiting**: Use middleware or dependency

## Testing
- **TestClient**: Use FastAPI's test client
- **Async tests**: Use pytest-asyncio
- **Fixtures**: DB, auth, mocks as fixtures
- **Coverage**: Test happy path + error cases

Example:
```python
@pytest.mark.asyncio
async def test_create_user(client: AsyncClient):
    response = await client.post(
        "/api/v1/users",
        json={"email": "test@example.com"}
    )
    assert response.status_code == 201
```

## Performance
- **Async everywhere**: All I/O operations async
- **Connection pooling**: Properly configured DB pools
- **Response models**: Use `response_model_exclude_unset`
- **Pagination**: Limit/offset or cursor-based

## Database Optimization
- **Indexes**: Add indexes on frequently queried fields (WHERE, JOIN, ORDER BY)
- **Query optimization**: Use select_in_load/joined_load for relationships, avoid N+1 queries
- **Connection pool**: Configure min/max pool size based on load
- **Query analysis**: Use EXPLAIN to identify slow queries
- **Batch operations**: Use bulk_insert/bulk_update for multiple records

## Caching Strategies
- **Redis**: For session data, rate limiting, distributed cache
- **In-memory**: functools.lru_cache for pure functions, expensive computations
- **Response caching**: Cache-Control headers for static/semi-static data
- **Cache invalidation**: Clear cache on writes, use TTL for time-sensitive data
- **Cache keys**: Descriptive, namespaced (e.g., `user:123:profile`)
