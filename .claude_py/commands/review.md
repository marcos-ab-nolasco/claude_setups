---
description: Comprehensive Python code review checking quality, patterns, type safety, and best practices
argument-hint: [optional: specific files/modules]
---

# Python Code Review

Review code: $ARGUMENTS

## Review Checklist:

### 1. **Type Safety**
- [ ] All functions have complete type hints
- [ ] No use of `Any` without justification
- [ ] Pydantic models for data validation where appropriate
- [ ] mypy passes in strict mode

### 2. **Code Quality**
- [ ] ruff linting passes
- [ ] Code formatted with ruff/black
- [ ] Imports sorted (ruff/isort)
- [ ] No unused imports or variables

### 3. **Patterns & Architecture**
- [ ] Follows async/await patterns correctly
- [ ] Proper error handling (specific exceptions)
- [ ] Event-driven patterns used appropriately
- [ ] Clear separation of concerns

### 4. **Naming & Readability**
- [ ] Descriptive names (no abbreviations)
- [ ] snake_case for functions/variables
- [ ] UPPER_CASE for constants
- [ ] Clear, self-documenting code

### 5. **Testing**
- [ ] Tests exist for new/changed code
- [ ] Tests cover edge cases
- [ ] Tests are behavior-focused, not implementation-focused

### 6. **Security & Performance**
- [ ] No SQL injection risks (use query builders)
- [ ] Async operations for I/O-bound tasks
- [ ] Proper resource cleanup (context managers)
- [ ] Secrets not hardcoded

## Actions:
1. Run automated checks: `ruff check . && mypy . && pytest`
2. Review code against checklist
3. Provide specific, actionable feedback
