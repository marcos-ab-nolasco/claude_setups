## Git Workflow
- Conventional commits (feat, fix, refactor, docs, test, chore)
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
- Type safety (mypy strict, no Any)
- TDD whenever possible
- Observability and structured error handling
- Automated tests (pytest, behavior-focused)
- Readability over cleverness

## Python Patterns
Types: mypy strict, full hints, no `Any`, Pydantic for validation/serial.
Async: all I/O async, `async with` resources, no blocking in async ctx.
Errors: custom exceptions w/ ctx (user_id, req_id), structured log, never suppress.
Fns: <50 lines, single resp, early return, named constants. Tools: ruff, mypy --strict.

FastAPI: routers+prefix, `Depends()` auth/DB/services, lifespan startup/shutdown.
DB: select_in_load/joined_load (no N+1), pool min/max, batch bulk ops.
Cache: Redis sessions/rate-limit, `lru_cache` pure fns, namespaced keys (`user:123:profile`), TTL.
Test: async TestClient, fixtures DB/auth, test happy+error paths.

## Skills
### Shared
- `reviewing-code`, `tdd`
- `diagnose` — debug loop (reproduce → hypothesise → fix → regression-test)
- `grill-with-docs` — alinha plano + constrói CONTEXT.md e ADRs inline
- `grill-me` — entrevista rápida sobre um plano (sem docs)
- `improve-codebase-architecture` — encontra oportunidades de refactor/aprofundamento
- `improve-code-arch-w-html` — idem, mas gera relatório HTML (Tailwind + Mermaid, diagramas before/after)
- `prototype` — throwaway pra testar lógica (terminal) ou UI (variações por URL param)
- `zoom-out` — mapa de módulos e callers quando perdido em área desconhecida
- `write-a-skill` — cria novas skills com estrutura correta
- `handoff` — compacta a conversa atual em doc de handoff para outro agente continuar
- `teach` — ensina um tópico de forma stateful (missões, lições HTML, registros de aprendizado)

### Workflow (opcional)
- `to-prd` — sintetiza um PRD do contexto atual em `docs/issues/` (markdown local)
- `to-issues` — quebra um PRD/plano em issues tracer-bullet em `docs/issues/`

### Python
- `langchain-agentic`, `event-driven-arch`
