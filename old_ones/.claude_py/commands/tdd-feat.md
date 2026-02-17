---
description: Implement feature using TDD (RED-GREEN-REFACTOR-CONNECT) methodology
argument-hint: [feature description]
---

# TDD Feature Implementation

Implement using Test-Driven Development: $ARGUMENTS

## Process (Follow Strictly):

### 🔴 RED Phase
1. Create `tests/test_{feature}.py`
2. Write failing tests (unit + integration + edge cases)
3. Run: `pytest tests/test_{feature}.py -v`
4. Confirm tests fail

### 🟢 GREEN Phase
1. Implement minimal code to pass tests
2. Run: `pytest tests/test_{feature}.py -v`
3. Repeat until all pass

### 🔵 REFACTOR Phase
1. Clean up: remove duplication, improve naming
2. Add/refine type hints
3. Run: `pytest tests/test_{feature}.py -v`
4. Quality check: `ruff check . && mypy .`

### 🔗 CONNECT Phase
1. Verify integration with existing code
2. Add E2E tests for full user flow
3. Run related tests to catch breaks

## Guidelines:
- Apply `tdd-workflow` skill principles
- Use `python-coding` for standards
- Use `fastapi-patterns` if API-related
- Test behavior, not implementation
- Keep tests isolated and independent

## Final Checklist:
- [ ] All tests passing
- [ ] Type hints complete (mypy strict)
- [ ] Linting clean (ruff)
- [ ] E2E tests included
- [ ] Existing code integration verified
