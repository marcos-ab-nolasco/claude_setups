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
- E2E type-safety (API → DB → UI)
- Observability and error monitoring
- Automated tests (behavior, not implementation)
- Readability over cleverness

## Next-TS Patterns
Server Components default → `'use client'` only: state/effects/browser APIs.
React 19: `use`, `useTransition`, `startTransition`, promises as props.
Data: React Query client-side, Server Actions mutations, no `useEffect` for fetch.
Loading: `<Suspense>`+`useSuspenseQuery` over `isLoading`. Error boundaries+retry.
Components: pure, no consts/fns inside body. Cache keys via enum, no magic strings.

TS: strict, never `any`/`as`, E2E types (API→DB→UI), infer when possible.
Exports: named only, no default exports, no index re-exports. Types > interfaces, close to usage.
Style: `SNAKE_CAPS` consts, `camelCase` fns, `kebab-case` files. Early return > nested if. Hashmaps > switch.
Avoid: Manager/Helper/Service suffixes, magic strings, redundant names (`users` not `userList`).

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
