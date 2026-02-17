---
name: python-coding
description: Core Python standards - type safety, async patterns, naming, error handling. Use for all Python code.
---

# Python Coding Standards

## Type Safety (mypy strict)
- **Full type hints**: All functions, methods, class attributes
- **No `Any`**: Use specific types, `Protocol`, or generics
- **Pydantic models**: For data validation and serialization
- **Type guards**: For runtime type narrowing

## Async/Await
- **I/O operations**: Always use async for network, file I/O, DB
- **Async context managers**: `async with` for resources
- **Error handling**: Try-except in async functions
- **Don't block**: Never use blocking calls in async code

## Naming Conventions
- **Functions/variables**: `snake_case`, descriptive, no abbreviations
- **Constants**: `UPPER_SNAKE_CASE`
- **Classes**: `PascalCase`
- **Private**: Prefix with `_` for internal use
- **Be specific**: `user_payment_deadline` not `data`

## Error Handling
- **Specific exceptions**: Create custom exception classes
- **Context**: Use error messages that help debugging
- **Logging**: Log errors with context (user_id, request_id, etc.)
- **Don't suppress**: Handle or propagate, never silent failures

## Code Organization
- **Imports**: Group by stdlib, third-party, local (ruff/isort)
- **Functions**: Single responsibility, < 50 lines ideal
- **Early returns**: Reduce nesting, improve readability
- **No magic values**: Extract to named constants

## Best Practices
- **Context managers**: For resource management
- **Comprehensions**: List/dict/set comprehensions when clear
- **f-strings**: For string formatting
- **Pathlib**: For file paths (not string concatenation)
- **Dataclasses/Pydantic**: For structured data

## Design Principles
- **SOLID**: Single responsibility, Open/closed, Liskov substitution, Interface segregation, Dependency inversion
- **DRY**: Don't repeat yourself - extract common logic
- **KISS**: Keep it simple - avoid premature optimization and unnecessary abstraction
- **YAGNI**: You aren't gonna need it - build what's needed now

## Security Checklist
- **Input validation**: Use Pydantic models, validate all user input
- **SQL injection**: Use ORMs/query builders, never raw SQL with string interpolation
- **XSS prevention**: Sanitize output, use templating engines that auto-escape
- **Secrets**: Use environment variables, never hardcode credentials
- **Dependencies**: Keep updated, audit for vulnerabilities (pip-audit)
