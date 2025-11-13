---
description: Review changes in current branch compared to base branch
argument-hint: [base-branch, default: main]
---

# Review Branch Changes

Compare current branch with: ${ARGUMENTS:-main}

## Process:
1. **Branch Info**:
   - Current branch: `git branch --show-current`
   - Base branch: ${ARGUMENTS:-main}
   - Divergence: `git log --oneline ${ARGUMENTS:-main}..HEAD`

2. **Show Changes**: Run `git diff ${ARGUMENTS:-main}...HEAD`

3. **Analyze Overall Changes**:
   - Feature scope and cohesion
   - Number of files changed
   - Lines added/removed
   - Commit history quality

4. **Review Code Quality**:
   - Type safety across all changes
   - Consistent patterns and style
   - Proper async/await usage
   - Error handling coverage
   - Test coverage

5. **Pre-merge Checklist**:
   - [ ] All commits are focused and well-described
   - [ ] `ruff check .` passes
   - [ ] `mypy .` passes
   - [ ] `pytest` passes with good coverage
   - [ ] No merge conflicts
   - [ ] Documentation updated if needed

6. **Provide Summary**:
   - Overall assessment
   - Issues that block merge
   - Suggestions for improvement
   - Approval status
