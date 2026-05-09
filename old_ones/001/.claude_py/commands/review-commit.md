---
description: Review changes from a specific commit
argument-hint: [commit-hash or HEAD~n]
---

# Review Specific Commit

Review commit: $ARGUMENTS

## Process:
1. **Show Commit Info**: Run `git show --stat $ARGUMENTS`
2. **Show Changes**: Run `git show $ARGUMENTS`
3. **Analyze Commit**:
   - Commit message quality (clear, descriptive)
   - Scope (focused, single responsibility)
   - Changes make sense together

4. **Review Code Changes**:
   - Type safety: Complete type hints
   - Code quality: ruff compliant, well-formatted
   - Patterns: Proper Python idioms, async where needed
   - Tests: Changes covered by tests

5. **Provide Assessment**:
   - Overall commit quality
   - Issues or concerns
   - Suggestions for improvement
   - What's done well
