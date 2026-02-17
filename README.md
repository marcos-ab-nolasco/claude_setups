# Claude Code Configurations

Three optimized `.claude/` directories for specialized development workflows following Anthropic best practices.

## Quick Start

Choose the configuration that matches your tech stack:

```bash
# Next.js + TypeScript frontend
cp -r .claude_next/ ~/.claude

# OR Python backend (FastAPI, LangChain, async patterns)
cp -r .claude_py_v2/ ~/.claude

# OR Fullstack monolith (Python backend + Next.js frontend)
cp -r .claude_fullstack/ ~/.claude
```

---

## `.claude_next/` — TypeScript/React

**For**: Next.js + React 19 + TypeScript applications.

### Included
- **Skills** (5):
  - `software-engineering` — core principles (naming, code org, error handling, testing)
  - `typescript` — type safety, naming conventions, tooling
  - `react-nextjs` — React 19 (use, useTransition, Server Components), App Router, Suspense
  - `reviewing-code` — checklist (type safety, clarity, React, security, accessibility, testing)
  - `writing` — commits, PRs, docs, error messages (Zinsser principles)

- **Commands** (7):
  - `create-feature` — branch → plan → implement → stage
  - `investigate` — discovery before planning (3-5 focused questions)
  - `investigate-batch` — batched discovery (5 questions per round, token efficient)
  - `open-pr` — commit → push → create PR with gh cli
  - `review-staged` — review staged changes against standards
  - `tdd-feat` — RED-GREEN-REFACTOR-CONNECT with vitest/jest
  - `trim` — reduce PR description by 70%

- **Agents** (1):
  - `code-reviewer` — read-only type-safety + clarity + React review

### Principles
- E2E type-safety (API → DB → UI)
- Observability and error monitoring
- Automated tests (behavior, not implementation)
- Readability over cleverness

---

## `.claude_py_v2/` — Python/FastAPI

**For**: Python backend, FastAPI APIs, async patterns, LangChain agents, event-driven systems.

### Included
- **Skills** (8):
  - `software-engineering` — shared core principles
  - `python-coding` — mypy strict, async/await, error handling, code organization
  - `fastapi-patterns` — routers, dependencies, testing, database optimization, caching
  - `langchain-agentic` — RAG, chains (LCEL), agents, custom tools, monitoring
  - `event-driven-arch` — event design, handlers, reliability patterns (at-least-once, DLQ)
  - `tdd-workflow` — RED-GREEN-REFACTOR-CONNECT (pytest focus)
  - `reviewing-code` — Python checklist (type hints, async, error handling, security)
  - `writing` — shared writing standards

- **Commands** (8):
  - `tdd-feat` — TDD with pytest (RED-GREEN-REFACTOR-CONNECT)
  - `create-feature` — branch → plan → implement → stage
  - `investigate` / `investigate-batch` — discovery protocols
  - `open-pr` — commit → push → PR
  - `review-staged` — staged changes review
  - `review-branch` — compare with base branch (ruff, mypy, pytest)
  - `trim` — PR description compression

- **Agents** (1):
  - `code-reviewer` — read-only Python specialist

### Principles
- Type safety (mypy strict, no `Any`)
- TDD (RED-GREEN-REFACTOR-CONNECT) whenever possible
- Observability and structured error handling
- Automated tests (pytest, behavior-focused)
- Readability over cleverness

---

## `.claude_fullstack/` — Python + TypeScript Monolith

**For**: Fullstack applications with Python/FastAPI backend + Next.js/TypeScript frontend in same repo.

### Structure
```
project/
├── backend/            (or projectX_backend/)
│   └── Python/FastAPI
├── frontend/           (or projectX_frontend/)
│   └── Next.js/TypeScript
└── ...
```

### Included
- **Skills** (10):
  - All from `.claude_next/` (software-engineering, typescript, react-nextjs, writing)
  - All from `.claude_py_v2/` (python-coding, fastapi-patterns, langchain-agentic, event-driven-arch)
  - `tdd-workflow` — merged (pytest + vitest/jest sections)
  - `reviewing-code` — **expanded** with cross-stack alignment checklist

- **Commands** (7):
  - All commands auto-detect ecosystem:
    - Files in `*backend*` or `*_backend*` → Python/FastAPI (ruff, mypy, pytest)
    - Files in `*frontend*` or `*_frontend*` → TypeScript/React (tsc, eslint, vitest)
    - Scoped commits: `feat(backend):` or `feat(frontend):`
  - `create-feature`, `investigate`, `investigate-batch`, `open-pr`, `review-staged`, `tdd-feat`, `trim`

- **Agents** (2):
  - `code-reviewer` — fullstack expert (Python + TypeScript checklists + cross-stack alignment)
  - `api-contract-checker` — **NEW** validates frontend API calls match backend endpoints

### Cross-Stack Review Checklist
- Request/response types match between frontend and backend
- Error codes handled consistently on both ends
- URL paths match between client calls and API routes
- Pagination/filter contracts aligned

### Principles
- E2E type-safety across the full stack
- Observability and error monitoring
- Automated tests (behavior, not implementation)
- Readability over cleverness

---

## File Constraints

All configurations follow Anthropic best practices:

| File | Limit | Compliance |
|------|-------|-----------|
| `CLAUDE.md` | < 30 lines | ✅ All pass (17–27 lines) |
| `SKILL.md` | < 50 lines | ✅ All pass (32–44 lines) |
| `settings.json` | — | ✅ Uses `paplay`, `includeCoAuthoredBy: false` |
| Background skills | — | ✅ `user-invocable: false` |
| Commands with side-effects | — | ✅ `disable-model-invocation: true` |

---

## Usage Examples

### Next.js Project
```bash
# Activate configuration
cp -r .claude_next/ ~/.claude

# Start a feature
/create-feature "Add user authentication with OAuth"

# Review before commit
/review-staged

# Open PR
/open-pr "Add OAuth2 authentication"
```

### Python Backend
```bash
# Activate configuration
cp -r .claude_py_v2/ ~/.claude

# Implement with TDD
/tdd-feat "Create payment processor"

# Review branch before merge
/review-branch main
```

### Fullstack Monolith
```bash
# Activate configuration
cp -r .claude_fullstack/ ~/.claude

# Feature spans frontend + backend
/create-feature "Add real-time notifications"

# Auto-detects which end changed, uses right tools
/review-staged

# Validate API contracts align
# (use the api-contract-checker agent when API changes)
```

---

## Key Differences

| Aspect | `.claude_next/` | `.claude_py_v2/` | `.claude_fullstack/` |
|--------|-----------------|------------------|----------------------|
| **Languages** | TypeScript/React | Python | Python + TypeScript |
| **Focus** | Frontend, type safety, React 19 | Backend, TDD, async, APIs | Both ends + alignment |
| **TDD Explicit** | Vitest/Jest pattern | Pytest (RED-GREEN-REFACTOR) | Both (pytest + vitest) |
| **Agents** | 1 (code-reviewer) | 1 (code-reviewer) | 2 (code-reviewer + api-checker) |
| **Skills** | 5 | 8 | 10 |
| **Commands** | 7 | 8 | 7 |

---

## Philosophy

These configurations eliminate **vague guidance** and replace it with **actionable opinions**:

❌ "Write clean code"
✅ "No `any` types, use mypy strict with Pydantic models"

❌ "Test thoroughly"
✅ "TDD: RED (failing tests) → GREEN (minimal code) → REFACTOR → CONNECT"

❌ "Handle errors"
✅ "Custom exceptions with context, structured logging, observability tools"

Each skill is **< 50 lines** (concise, referential), each CLAUDE.md is **< 30 lines** (rules Claude won't infer alone).

---

## Customization

Each configuration is self-contained. To customize:

1. **Edit CLAUDE.md** — adjust core principles if needed
2. **Expand skills** — add domain-specific knowledge (e.g., GraphQL, Stripe, Auth0)
3. **Add commands** — create scripts for team workflows
4. **Create agents** — specialized reviewers, architects, security auditors

Example: Add a `graphql-patterns` skill or `security-checklist` agent to `.claude_next/skills/`.

---

## Getting Help

- Read `CLAUDE.md` in your chosen config for the 3–4 core principles
- Reference skills directly (e.g., `/react-nextjs` invokes the React 19 skill)
- Use commands for structured workflows (e.g., `/investigate` before planning)
- Agents provide deep review (code-reviewer, api-contract-checker)

---

## License

Free to use, modify, and share. No restrictions.

---

## Contributing

Improvements welcome. Submit issues or PRs to refine skills, add commands, or improve agents.
