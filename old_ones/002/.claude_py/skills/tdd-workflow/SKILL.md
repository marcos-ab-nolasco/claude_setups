---
name: tdd-workflow
description: Test-Driven Development workflow (RED-GREEN-REFACTOR-CONNECT).
user-invocable: false
---

# TDD Workflow

## RED: Write Failing Tests
Create `tests/test_{feature}.py`, write unit + integration + edge cases
Run: `pytest tests/test_{feature}.py -v` — confirm they fail

## GREEN: Make Tests Pass
Implement minimal code, run tests, repeat until all pass

## REFACTOR: Improve Quality
Remove duplication, improve naming, refine types. Run tests after each change
Quality check: `ruff check . && mypy .`

## CONNECT: Verify Integration
Verify callers, add E2E tests, run full suite: `pytest tests/ -v`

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
```

## Test Execution Strategy
- **RED/GREEN**: Only new test file (fast feedback)
- **REFACTOR**: New file + related tests
- **CONNECT**: Full suite for integration issues

## Commands
- Specific: `pytest tests/test_file.py::test_name -v`
- Coverage: `pytest --cov=src/module`
- Failed: `pytest --lf` | First fail: `pytest -x` | Parallel: `pytest -n auto`
