---
name: reviewing-code
description: Code review checklist and output format. Use when reviewing PRs, commits, or diffs, or user says "review this", "check this code", "looks good?", "LGTM?".
---

# Code Review Standards

## Checklist
- [ ] **Type Safety**: No `any`, minimal `as`, E2E type coverage
- [ ] **Clarity**: Descriptive names, early returns, flat code, no magic strings/numbers
- [ ] **React** (if applicable): Pure components, React Query, Suspense/Error boundaries
- [ ] **Security**: Input validation, query builders (no raw SQL), no exposed secrets
- [ ] **Accessibility**: Semantic HTML, ARIA labels, keyboard navigation
- [ ] **Testing**: Tests behavior not implementation, bug fixes have tests

## Output Format
```
## Summary
[What changed]

## Issues
### Critical (blocks merge)
- [Issue]: [Fix]

### Suggested (improve quality)
- [Issue]: [Fix]

## Status
Approved | Minor changes | Needs work
```

## Priority
Critical (security, types, breaking) > High (maintainability) > Medium (naming) > Low (style)
