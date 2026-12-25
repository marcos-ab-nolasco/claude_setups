---
description: Plan and implement a new feature with branch, code, and staging
argument-hint: [feature description]
disable-model-invocation: true
---

# Create Feature

Implement: $ARGUMENTS

## Workflow

### 1. Branch Creation
```bash
git checkout main && git pull
git checkout -b feat/<feature-name>
```

### 2. Planning Phase
- Analyze existing codebase patterns
- Identify integration points
- Break into small, atomic tasks
- Plan for type-safety (mypy strict)

### 3. Implementation
Apply `python-coding` and `fastapi-patterns` skills:
- Full type hints, no `Any`
- Pydantic models for validation
- Async for all I/O
- Custom exceptions with context

### 4. Quality Checks
- [ ] Type-safe (mypy strict passes)
- [ ] Error handling with structured logging
- [ ] Tests for behavior (pytest)
- [ ] Linting clean (ruff)

### 5. Stage Changes
```bash
git add -A
```

Leave all changes staged for review before commit.
