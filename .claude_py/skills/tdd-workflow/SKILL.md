---
name: tdd-workflow
description: Test-Driven Development workflow. Use when implementing new features with tests-first approach.
---

# TDD Workflow (RED-GREEN-REFACTOR-CONNECT)

## Phase 1: RED (Write Failing Tests)
1. **Create test file**: `tests/test_{feature_name}.py`
2. **Write comprehensive tests** that WILL FAIL:
   - Unit tests: Individual functions/methods
   - Integration tests: Feature with dependencies (DB, cache, etc.)
   - Edge cases and error conditions
3. **Run tests**: `pytest tests/test_{feature_name}.py -v`
4. **Confirm they fail** (expected)

## Phase 2: GREEN (Make Tests Pass)
1. **Implement minimal code** to make tests pass
2. **Don't over-engineer** - just make it work
3. **Run tests**: `pytest tests/test_{feature_name}.py -v`
4. **Repeat** until all tests pass

## Phase 3: REFACTOR (Improve Quality)
1. **Clean up implementation**:
   - Remove duplication
   - Improve naming
   - Add/refine type hints
   - Optimize only if needed
2. **Run tests after each change**: Ensure they still pass
3. **Check quality**: `ruff check . && mypy .`

## Phase 4: CONNECT (Verify Integration)
1. **Check caller integration**:
   - Does existing code call your new feature?
   - Are all parameters passed correctly?
   - Any integration gaps? (e.g., missing parameters)
2. **Add E2E tests**: Full user flow from entry point to database
3. **Run related tests**: `pytest tests/test_{related}*.py -v`

## Testing Best Practices
- **Test behavior**, not implementation
- **Descriptive test names**: `test_user_creation_fails_with_duplicate_email`
- **AAA pattern**: Arrange, Act, Assert
- **Fixtures**: Centralize in `tests/fixtures/`
- **Isolation**: Each test independent, can run in any order

## Pytest Patterns
```python
@pytest.mark.asyncio
async def test_feature_creates_record(db_session):
    # Arrange
    input_data = {"name": "test"}

    # Act
    result = await service.create(input_data, session=db_session)

    # Assert
    assert result.name == "test"
    assert result.id is not None
```

## Test Execution Strategy

**Progressive testing** - Run only what's needed for fast feedback:

### During TDD Cycles (RED-GREEN-REFACTOR)
1. **RED/GREEN phases**: Run ONLY the new test file
   ```bash
   pytest tests/test_new_feature.py -v
   ```
2. **REFACTOR phase**: Run new file + directly related tests
   ```bash
   pytest tests/test_new_feature.py tests/test_related.py -v
   ```

### After Feature Complete (CONNECT)
3. **CONNECT phase**: Run full suite to catch integration issues
   ```bash
   pytest tests/ -v
   # or project-specific command like: make test
   ```

**Rationale**:
- Fast feedback during development (seconds vs minutes)
- Avoid unrelated test failures during TDD cycles
- Full suite validates integration when feature is complete

## Pytest Commands
- Run specific test: `pytest tests/test_file.py::test_name -v`
- Run with coverage: `pytest tests/test_file.py --cov=src/module`
- Run failed tests only: `pytest --lf`
- Stop on first failure: `pytest -x`
- Run in parallel: `pytest -n auto` (requires pytest-xdist)
