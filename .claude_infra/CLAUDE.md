## Git Workflow
- Conventional commits (feat, fix, refactor, docs, test, chore)
- Subjects: max 72 chars, imperative mood
- No "Claude Code" in messages
## Work conventions

### Commits and version
- Subject `type(scope): summary`, scope required, all in English: `fix(auth): retry the token refresh once before failing`.
- The message describes the change and nothing else: no `Co-Authored-By` trailer, no AI attribution.
- Semver `x.Y.z`. `z`: data only (a message text, a setting value, an item in a list or map). `Y`: any logic (a new branch, a condition, error handling) or more than a few lines, `fix` commits included. `x`: an app-wide change, rare. Torn between `z` and `Y`: `Y`.
- One bump per MR, in its own commit: `build(version): bump version to X.Y.Z`. Review-fix rounds add new commits on top, with no amend and no second bump.
- In review, version is a finding only when the MR has no bump or the bump level misreads the change. Collisions with `main` or another open MR are team practice: whoever merges later rebumps.
- A dep pinned to its own MR branch (`some-lib @ git+https://...@feat/...`) is deliberate. It is a finding only when the branch is wrong or the commit is missing.

### Across repos
- Before stating what another repo does, `git -C <repo> fetch` and read `origin/main`: local checkouts lag months behind.
- Link a file in another repo by its absolute path, at the local checkout's line. If that spot differs from `origin/main`, say so.
- An internal package (a dependency built from another repo of the team) missing from `.venv` whose code would change your conclusion: install it and read the real code. For another branch's version, use a worktree of `origin/<branch>` outside the checkout. Report "could not check" only after the install fails, naming what failed.

## Behavior

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

### 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

### 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

### Naming
- Spell names out: `key`, `message`, `rule_actions` over `k`, `msg`, `ra`.

## Principles
- Declarative & idempotent — re-applying a config changes nothing
- Secrets out of git — credentials live in `.env`, only `.env.example` is committed
- Pin versions — explicit image/chart tags, never `:latest`
- Least exposure — internal networks by default; expose only the entry point
- Observability of the observability — the stack monitors itself (self-scrape, deadman alerts)
- Validate before commit — `docker compose config`, `promtool`, `amtool`, `yamllint`
- Readability over cleverness
## Infra Patterns
Compose: pin image tags (no `:latest`), set `mem_limit`/`cpus` and `restart: unless-stopped`, add `healthcheck`, prefer named volumes over bind mounts for state. Internal `networks` by default — publish a port only for the single entry point.
Secrets: never commit credentials. `.env` (gitignored) + committed `.env.example`; interpolate via `${VAR}`. Containers that read env at runtime (Alloy `env()`, Nginx templates) need a restart after `.env` changes.
Validate before commit: `docker compose config` (syntax + interpolation), `yamllint -c yamllint.yml .`, `promtool check config/rules`, `amtool check-config`, `alloy fmt`/`validate`, `nginx -t`.

Prometheus: identity via `external_labels` (cluster/region), not per-target. Set `scrape_interval`+`scrape_timeout`; keep cardinality low (drop noisy labels with `metric_relabel_configs`). Recording rules for expensive queries; alerting rules with a `for:` debounce and a `severity` label. One isolated instance + volume per tenant when isolation matters.
Alertmanager: `route` tree groups by a stable label (`alertname`, `cluster`); `group_wait`/`group_interval`/`repeat_interval` tuned per severity; `inhibit_rules` so a critical mutes its warnings. Add a deadman's-switch alert (always firing) to detect a dead pipeline. Receiver secrets via `*_file` or env, never inline.
Grafana: provision everything as code — datasources + dashboard providers under `provisioning/`, dashboards as JSON in git. No manual UI edits (they vanish on redeploy). Grafana talks to Prometheus over the internal network, bypassing the proxy.
Alloy: declarative pipeline (`prometheus.scrape` → `prometheus.relabel` → `prometheus.remote_write`); read config with `env()` at runtime; `relabel` rules attach identity labels to every metric.
Nginx: single entry point with basic auth (`htpasswd`); maps a port/path to each backend; run `nginx -t` before any reload.
YAML: 2-space indent, no tabs; anchors/aliases (`&x`/`*x`) for repeated blocks; lint with the repo's `yamllint.yml`.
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
- `contraexemplo` — tenta derrubar uma regra de negócio recebida pronta (ticket, áudio, planilha): nomeia o invariante do domínio e calcula contraexemplos com números, antes ou depois de implementar (user-invoked)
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

### Infra (Docker / observability)
- `validating-configs` — valida configs num loop até passar (compose, yamllint, promtool, amtool, alloy)
