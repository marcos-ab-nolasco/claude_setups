## Project Structure
Fullstack monolith: Python/FastAPI backend + Next.js/TypeScript frontend.
- Backend and frontend live in separate root-level directories
  (e.g., `backend/` + `frontend/`, or `projectX_backend/` + `projectX_frontend/`)
- Tasks are usually isolated to one end
- When working on one end, READ the other end's API contracts for alignment

## Git Workflow
- Conventional commits with scope: feat(backend):, feat(frontend):, feat(api):
- Subjects: max 72 chars, imperative mood
- No "Claude Code" in messages

## Behavior

### Think Before Coding
- State assumptions explicitly before implementing. If uncertain, ask.
- If multiple interpretations exist, present them — don't pick silently.
- If something is unclear, stop. Name what's confusing. Ask.
- If a simpler approach exists, say so. Push back when warranted.

### Simplicity First
- Write the minimum code that solves the problem. Nothing speculative.
- No abstractions for single-use code.
- No features, configurability, or error handling that wasn't requested.
- If you wrote 200 lines and it could be 50, rewrite it.

### Surgical Changes
- Touch only what the task requires. Don't improve adjacent code.
- Match existing style, even if you'd do it differently.
- Remove imports/variables/functions that YOUR changes made unused.
- Don't delete pre-existing dead code unless asked — mention it instead.

### Goal-Driven Execution
Transform tasks into verifiable goals before starting:
- "Add validation" → write tests for invalid inputs, then make them pass
- "Fix the bug" → write a test that reproduces it, then make it pass

For multi-step tasks, state a brief plan with explicit verify steps:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
```

## Principles
- E2E type-safety across the full stack
- Observability and error monitoring
- Automated tests (behavior, not implementation)
- Readability over cleverness

## Skills
### Shared
- `software-engineering`, `reviewing-code`, `writing`, `tdd-workflow`

### Backend (Python/FastAPI)
- `python-coding`, `fastapi-patterns`, `langchain-agentic`, `event-driven-arch`

### Frontend (Next.js/TypeScript)
- `typescript`, `react-nextjs`
