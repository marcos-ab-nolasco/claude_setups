---
description: Plan and implement a new feature with branch, code, and staging
argument-hint: [feature description]
disable-model-invocation: true
---

# Create Feature

Implement: $ARGUMENTS

## Workflow

### 1. Branch Creation
```bash
git checkout main && git pull
git checkout -b feat/<feature-name>
```

### 2. Planning Phase
- Analyze existing codebase patterns
- Identify integration points
- Break into small, atomic tasks
- Plan for e2e type-safety

### 3. Implementation
Apply `typescript` and `react-nextjs` skills:
- Descriptive names, early returns, no `any`
- React Query for data, Suspense + Error Boundaries
- Components pure (no constants inside)

### 4. Quality Checks
- [ ] Type-safe end-to-end
- [ ] Error handling with monitoring
- [ ] Accessibility (semantic HTML, ARIA, keyboard)
- [ ] Security (input validation, no raw SQL, no secrets)
- [ ] Tests for behavior

### 5. Stage Changes
```bash
git add -A
```

Leave all changes staged for review before commit.
