---
name: reviewing-code
description: Python code review checklist and output format — the stack-specific standards source the /code-review skill's Standards axis consults. Use when /code-review needs the stack checklist, or for a quick standalone checklist pass over a diff.
---

# Code Review Standards (Python)

## Checklist
- [ ] **Type Safety**: Full type hints (mypy strict), no `Any`, Pydantic models
- [ ] **Clarity**: Descriptive names, early returns, flat code, no magic values, functions < 50 lines
- [ ] **Async**: I/O async, no blocking calls, proper `async with`
- [ ] **Error Handling**: Custom exceptions with context, structured logging, no silent failures
- [ ] **Security**: Input validation (Pydantic), ORM/query builders, no exposed secrets
- [ ] **Testing**: Tests behavior not implementation, AAA pattern, bug fixes have tests

## Output Format
```
## Summary
[What changed]

## Issues
### Critical (blocks merge)
- [Issue]: [Fix]

### Suggested (improve quality)
- [Issue]: [Fix]

## Status
Approved | Minor changes | Needs work
```

## Priority
Critical (security, types, breaking) > High (maintainability) > Medium (naming) > Low (style)
