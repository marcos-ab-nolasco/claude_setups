---
description: Review staged changes against project standards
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

**Type Safety**: No `any`, minimal `as`, E2E type coverage
**Clarity**: Descriptive names, early returns, no magic strings/numbers
**React** (if applicable): Pure components, React Query, Suspense/Error boundaries
**Security**: Input validation, query builders, no exposed secrets
**Accessibility**: Semantic HTML, ARIA labels, keyboard navigation
**Testing**: Tests behavior, bug fixes have tests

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
