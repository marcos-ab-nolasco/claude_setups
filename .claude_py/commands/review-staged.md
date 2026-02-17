---
description: Review staged changes against Python project standards
allowed-tools: Bash(git:*)
---

# Review Staged Changes

Review all staged changes for quality and adherence to standards.

## Process

### 1. Get Staged Changes
```bash
git diff --cached
```

### 2. Review Checklist

**Type Safety**: Full type hints, no `Any`, Pydantic models, mypy strict
**Clarity**: Descriptive names, early returns, no magic values, functions < 50 lines
**Async**: I/O operations async, no blocking calls, proper `async with`
**Error Handling**: Custom exceptions, structured logging, no silent failures
**Security**: Input validation (Pydantic), ORM/query builders, no exposed secrets
**Testing**: Tests behavior, bug fixes have tests, AAA pattern

### 3. Output

```
## Summary
[Brief overview of changes]

## Issues Found
### Critical (must fix)
- [Issue + suggestion]

### Suggested (should fix)
- [Issue + suggestion]

## Approval
Ready to commit | Minor fixes needed | Needs changes
```
