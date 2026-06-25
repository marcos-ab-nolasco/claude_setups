## Python Patterns
Types: mypy strict, full hints, no `Any`, Pydantic for validation/serial.
Async: all I/O async, `async with` resources, no blocking in async ctx.
Errors: custom exceptions w/ ctx (user_id, req_id), structured log, never suppress.
Fns: <50 lines, single resp, early return, named constants. Tools: ruff, mypy --strict.

FastAPI: routers+prefix, `Depends()` auth/DB/services, lifespan startup/shutdown.
DB: select_in_load/joined_load (no N+1), pool min/max, batch bulk ops.
Cache: Redis sessions/rate-limit, `lru_cache` pure fns, namespaced keys (`user:123:profile`), TTL.
Test: async TestClient, fixtures DB/auth, test happy+error paths.

