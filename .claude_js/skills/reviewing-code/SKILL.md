---
name: reviewing-code
description: TypeScript/React code review checklist and output format — the stack-specific standards source the /code-review skill's Standards axis consults. Use when /code-review needs the stack checklist, or for a quick standalone checklist pass over a diff.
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
