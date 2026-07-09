## Skills
### Design & arquitetura (vocabulário compartilhado)
- `codebase-design` — vocabulário de deep modules (module, interface, depth, seam, adapter, leverage, locality) + princípios de design testável
- `domain-modeling` — constrói/afia o modelo de domínio: glossário em `CONTEXT.md` e ADRs em `docs/adr/`, inline
- `improve-codebase-architecture` — acha oportunidades de aprofundamento → relatório HTML (Tailwind + Mermaid, before/after); delega a `/codebase-design` + `/domain-modeling` [espelho do Matt Pocock; user-invoked]
- `improve-code-arch-md` — idem, mas saída em lista markdown (sem HTML, self-contained); variante nossa

### Grilling
- `grilling` — loop de entrevista compartilhado (model-invoked; usado por `grill-me` e `grill-with-docs`)
- `grill-me` — roda um `/grilling` (user-invoked)

### Shared
- `code-review` — review em dois eixos do diff desde um ponto fixo: Standards (padrões do repo + smells de Fowler + checklist do `reviewing-code`) e Spec (ticket/spec de origem em `docs/issues/`), em sub-agents paralelos
- `reviewing-code` — checklist de review por stack; fonte de standards consumida pelo `/code-review`
- `research` — pesquisa uma questão em fontes primárias via background agent; salva achados em markdown no repo, com citações
- `tdd` — red-green-refactor em seams pré-acordados; delega design de interface ao `/codebase-design`
- `diagnosing-bugs` — debug loop (reproduce → minimise → hypothesise → instrument → fix → regression-test)
- `resolving-merge-conflicts` — resolve um merge/rebase em andamento (preserva ambas intenções, roda checks, finaliza)
- `prototype` — throwaway pra testar lógica (terminal) ou UI (variações por URL param)
- `zoom-out` — mapa de módulos e callers quando perdido em área desconhecida
- `writing-great-skills` — referência p/ escrever/editar skills (vocabulário + princípios; caça no-ops na frase)
- `handoff` — compacta a conversa atual em doc de handoff para outro agente continuar
- `teach` — ensina um tópico de forma stateful (missões, lições HTML, registros de aprendizado)

### Workflow (opcional)
Pipeline: `grill-with-docs` → `to-spec` → `to-tickets` → `implement`. Quando o trabalho é grande demais pra uma grelha resolver, `wayfinder` assume a entrada.
- `grill-with-docs` — roda um `/grilling` usando `/domain-modeling` (user-invoked)
- `wayfinder` — planeja trabalho grande demais pra uma sessão como mapa de tickets de investigação em `docs/issues/<effort>/`; desemboca no `/to-spec`
- `to-spec` — sintetiza um spec (PRD) do contexto atual em `docs/issues/` (markdown local)
- `to-tickets` — quebra um spec/plano em tickets tracer-bullet em `docs/issues/`, com blocking edges
- `implement` — implementa UM ticket por invocação com `/tdd`; commit por fatia, lint + suite completa no fim, oferece `/code-review`
