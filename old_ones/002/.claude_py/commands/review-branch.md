---
description: Review changes in current branch compared to base branch
argument-hint: [base-branch, default: main]
allowed-tools: Bash(git:*)
---

# Review Branch Changes

Compare current branch with: ${ARGUMENTS:-main}

## Process

### 1. Branch Info
```bash
git branch --show-current
git log --oneline ${ARGUMENTS:-main}..HEAD
```

### 2. Show Changes
```bash
git diff ${ARGUMENTS:-main}...HEAD
```

### 3. Review Code Quality
- Type safety across all changes (mypy strict)
- Consistent patterns and style
- Proper async/await usage
- Error handling coverage
- Test coverage

### 4. Pre-merge Checklist
- [ ] Commits are focused and well-described
- [ ] `ruff check .` passes
- [ ] `mypy .` passes
- [ ] `pytest` passes with good coverage
- [ ] No merge conflicts

### 5. Summary
- Overall assessment
- Issues that block merge
- Suggestions for improvement
- Approval status
