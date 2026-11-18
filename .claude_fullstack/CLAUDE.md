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

## Python Patterns
Types: mypy strict, full hints, no `Any`, Pydantic for validation/serial.
Async: all I/O async, `async with` resources, no blocking in async ctx.
Errors: custom exceptions w/ ctx (user_id, req_id), structured log, never suppress.
Fns: <50 lines, single resp, early return, named constants. Tools: ruff, mypy --strict.

FastAPI: routers+prefix, `Depends()` auth/DB/services, lifespan startup/shutdown.
DB: select_in_load/joined_load (no N+1), pool min/max, batch bulk ops.
Cache: Redis sessions/rate-limit, `lru_cache` pure fns, namespaced keys (`user:123:profile`), TTL.
Test: async TestClient, fixtures DB/auth, test happy+error paths.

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
### Design & arquitetura (vocabulário compartilhado)
- `codebase-design` — vocabulário de deep modules (module, interface, depth, seam, adapter, leverage, locality) + princípios de design testável
- `domain-modeling` — constrói/afia o modelo de domínio: glossário em `CONTEXT.md` (multi-contexto via `CONTEXT-MAP.md`) e ADRs em `docs/adr/`, inline
- `improve-codebase-architecture` — acha oportunidades de aprofundamento → relatório HTML (Tailwind + Mermaid, before/after); delega a `/codebase-design` + `/domain-modeling` [espelho do Matt Pocock; user-invoked]

### Grilling
- `grilling` — entrevista em rounds: pergunta toda a fronteira da árvore de decisão de uma vez, cada pergunta redigida p/ "sim" aceitar a recomendação; respostas enumeráveis via AskUserQuestion; fatos via sub-agents (model-invoked; usado por `grill-me` e `grill-with-docs`)
- `grill-me` — roda um `/grilling` (user-invoked)

### Shared
- `code-review` — review em dois eixos do diff desde um ponto fixo: Standards (padrões documentados do repo + smells de Fowler) e Spec (ticket/spec de origem em `docs/issues/`), em sub-agents paralelos com contexto novo
- `pr` — template de descrição de PR: Summary (diagrama/diff-sketch), Evidence (antes/depois), Merge Danger (porta de 1 ou 2 vias + blast radius)
- `mr` — preenche o template de MR do GitLab (`.gitlab/merge_request_templates/`) com view, evidência e merge danger; passa `trim`, reescreve em PT-BR e abre o MR como draft (user-invoked)
- `research` — pesquisa uma questão em fontes primárias via background agent; salva achados em markdown no repo, com citações
- `tdd` — red-green-refactor em seams pré-acordados; delega design de interface ao `/codebase-design`
- `diagnosing-bugs` — debug loop (reproduce → minimise → hypothesise → instrument → fix → regression-test)
- `resolving-merge-conflicts` — resolve um merge/rebase em andamento (preserva ambas intenções, roda checks, finaliza)
- `prototype` — throwaway pra testar lógica (HTML demo compartilhável) ou UI (variações por URL param)
- `zoom-out` — mapa de módulos e callers quando perdido em área desconhecida
- `writing-for-agents` — referência p/ escrever qualquer doc que agente consome (skills, AGENTS.md/CLAUDE.md; vocabulário + princípios; caça no-ops na frase)
- `handoff` — compacta a conversa atual em doc de handoff para outro agente continuar
- `teach` — ensina um tópico de forma stateful (missões, lições HTML, registros de aprendizado)
- `wizard` — gera um wizard bash interativo que guia um humano por passos que só ele pode fazer (credenciais, dashboards de terceiros, migrações one-off)
- `wait-what` — "não entendi, re-explica" — repitch da última mensagem em linguagem simples + termos do `CONTEXT.md` (user-invoked)
- `retro` — retrospectiva de uma sessão de agente: propõe melhorias no ambiente (navegação, checks automáticos, coding standards, CLAUDE.md, economia de tools) (user-invoked)
- `to-questionnaire` — transforma uma decisão que você não consegue responder sozinho num questionário markdown pra outra pessoa preencher (user-invoked)

### Workflow (opcional)
Pipeline: `grill-with-docs` → `to-spec` → `to-tickets` → `implement` (ou `implement-spec`). Quando o trabalho é grande demais pra uma grelha resolver, `wayfinder` assume a entrada.
- `grill-with-docs` — roda um `/grilling` usando `/domain-modeling` (user-invoked)
- `wayfinder` — planeja trabalho grande demais pra uma sessão como mapa de tickets de decisão em `docs/issues/<effort>/`; desemboca no `/to-spec`
- `to-spec` — sintetiza um spec do contexto atual em `docs/issues/` (markdown local)
- `to-tickets` — quebra um spec/plano em tickets tracer-bullet em `docs/issues/`, com blocking edges
- `implement` — implementa UM ticket por invocação com `/tdd`; commit por fatia, lint + suite completa no fim, oferece `/code-review`
- `implement-spec` — implementa a spec inteira: 1 sub-agent por ticket AFK (worktree própria, `/tdd`), merge numa branch de integração seguindo a fronteira do grafo, `/code-review` no fim (user-invoked)

### Backend (Python/FastAPI)
- `langchain-agentic`, `event-driven-arch`
