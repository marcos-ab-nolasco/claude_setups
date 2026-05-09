---
name: reviewing-code
description: Python code review checklist and output format. Use when reviewing PRs, commits, or diffs, or user says "review this", "check this code", "looks good?", "LGTM?".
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
