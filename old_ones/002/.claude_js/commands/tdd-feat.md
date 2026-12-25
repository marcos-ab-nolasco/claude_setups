---
description: Implement feature using TDD (RED-GREEN-REFACTOR-CONNECT) with Vitest/Jest
argument-hint: [feature description]
---

# TDD Feature Implementation

Implement using Test-Driven Development: $ARGUMENTS

## Process

### RED Phase
1. Create test file: `__tests__/{feature}.test.ts`
2. Write failing tests (unit + integration + edge cases)
3. Run: `npx vitest run __tests__/{feature}.test.ts` (or `jest`)
4. Confirm tests fail

### GREEN Phase
1. Implement minimal code to pass tests
2. Run tests again
3. Repeat until all pass

### REFACTOR Phase
1. Clean up: remove duplication, improve naming, refine types
2. Run tests after each change
3. Quality check: `npx tsc --noEmit && npx eslint .`

### CONNECT Phase
1. Verify integration with existing code
2. Add E2E tests for full user flow
3. Run related tests to catch breaks

## Guidelines
- Apply `tdd-workflow` principles if available, otherwise follow RED-GREEN-REFACTOR-CONNECT
- Apply `typescript` and `react-nextjs` skills
- Test behavior, not implementation
- Keep tests isolated and independent

## Final Checklist
- [ ] All tests passing
- [ ] Types complete (tsc --noEmit clean)
- [ ] Linting clean (eslint)
- [ ] E2E tests included
- [ ] Integration verified
