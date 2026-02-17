---
description: Review unstaged and staged changes before committing
---

# Review Uncommitted Changes

Review all changes in working directory (unstaged + staged).

## Process:
1. **Show Status**: Run `git status` to see changed files
2. **Show Diff**: Run `git diff HEAD` to see all changes
3. **Run Checks**:
   - `ruff check .` - Check linting
   - `mypy .` - Check type hints
   - `pytest -x` - Run tests (stop on first failure)

4. **Review Against Standards**:
   - Type safety: Complete type hints, no `Any`
   - Code quality: Clean, readable, well-named
   - Patterns: Proper async/await, error handling
   - Tests: New/changed code has tests

5. **Provide Feedback**:
   - Highlight issues found
   - Suggest specific improvements
   - Note what's done well
