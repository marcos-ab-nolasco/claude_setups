## Skills
### Design & arquitetura (vocabulário compartilhado)
- `codebase-design` — vocabulário de deep modules (module, interface, depth, seam, adapter, leverage, locality) + princípios de design testável
- `domain-modeling` — constrói/afia o modelo de domínio: glossário em `CONTEXT.md` e ADRs em `docs/adr/`, inline
- `improve-codebase-architecture` — acha oportunidades de aprofundamento → relatório HTML (Tailwind + Mermaid, before/after); delega a `/codebase-design` + `/domain-modeling` [espelho do Matt Pocock; user-invoked]
- `improve-code-arch-md` — idem, mas saída em lista markdown (sem HTML, self-contained); variante nossa

### Grilling
- `grilling` — loop de entrevista compartilhado (model-invoked; usado pelos dois abaixo)
- `grill-me` — roda um `/grilling` (user-invoked)
- `grill-with-docs` — roda um `/grilling` usando `/domain-modeling` (user-invoked)

### Shared
- `reviewing-code`
- `tdd` — red-green-refactor; delega design de interface ao `/codebase-design`
- `diagnosing-bugs` — debug loop (reproduce → minimise → hypothesise → instrument → fix → regression-test)
- `resolving-merge-conflicts` — resolve um merge/rebase em andamento (preserva ambas intenções, roda checks, finaliza)
- `prototype` — throwaway pra testar lógica (terminal) ou UI (variações por URL param)
- `zoom-out` — mapa de módulos e callers quando perdido em área desconhecida
- `writing-great-skills` — referência p/ escrever/editar skills (vocabulário + princípios; caça no-ops na frase)
- `handoff` — compacta a conversa atual em doc de handoff para outro agente continuar
- `teach` — ensina um tópico de forma stateful (missões, lições HTML, registros de aprendizado)

### Workflow (opcional)
- `to-prd` — sintetiza um PRD do contexto atual em `docs/issues/` (markdown local)
- `to-issues` — quebra um PRD/plano em issues tracer-bullet em `docs/issues/`
