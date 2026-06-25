---
name: setup-claude
description: Bootstrap or update a .claude/ directory in a target project from this library's templates. Asks about project type and optional skills, then assembles the right config from src/ via build.sh. Use when setting up Claude Code for a new or existing project, or user says "setup claude", "init claude", "configure claude", "setup novo projeto", "inicializar projeto", "atualizar claude", "sincronizar skills".
---

# Setup Claude

Bootstrap ou atualiza um `.claude/` num projeto alvo, **montando** a config a partir
da fonte única `src/` via `build.sh`. Não há cópia de árvore pronta — `build.sh`
assembla `_core` + overlays na hora, então a config gerada é sempre fresca.

**Deve ser rodada da raiz desta biblioteca** (diretório com `build.sh` e `src/`).

## Stacks

| Tipo | stack (arg do build.sh) |
|---|---|
| Python / FastAPI | `py` |
| JavaScript / TypeScript / Next.js | `js` |
| Fullstack (Python + Next.js) | `fullstack` |

Skills opcionais (sempre presentes no build; removidas se não selecionadas):
`to-prd`, `to-issues` (todos os stacks) · `langchain-agentic`, `event-driven-arch`
(só `py`/`fullstack`).

## Workflow

### 1. Validar ambiente

```bash
test -f build.sh && test -d src && echo ok
```

Se não imprimir `ok`: pare com "Not in the claude library root (need build.sh + src/). Navigate to it first."

### 2. Determinar diretório alvo

Se `$ARGUMENTS` fornecido, usar como caminho alvo. Caso contrário, perguntar ao usuário.

```bash
ls -d <target>
```

Se não existir: pare com "Target directory not found."

### 3. Detectar modo: novo ou atualizar

```bash
ls -d <target>/.claude 2>/dev/null
```

- **Não existe** → [Fluxo: Setup Novo](#fluxo-setup-novo)
- **Existe** → AskUserQuestion: "`.claude/` já existe. O que fazer?"
  - "Atualizar (sincronizar skills, preservar customizações)" → [Fluxo: Atualizar](#fluxo-atualizar)
  - "Recriar do zero (sobrescreve tudo)" → [Fluxo: Setup Novo](#fluxo-setup-novo)
  - "Cancelar"

---

## Fluxo: Setup Novo

### N1. Tipo de projeto

AskUserQuestion (single-select): Python / JS / Fullstack → define `stack`.

### N2. Skills opcionais

AskUserQuestion (multi-select, **todos os tipos**) — workflow PRD→issues em markdown local (`docs/issues/`):
- PRD a partir do contexto atual (`to-prd`)
- Quebrar plano/PRD em issues tracer-bullet (`to-issues`)

AskUserQuestion (multi-select, skip se `js`) — Python ou Fullstack:
- LangChain / RAG / agents (`langchain-agentic`)
- Event-driven architecture (`event-driven-arch`)

### N3. Montar a config

```bash
./build.sh <stack> <target>/.claude
rm -rf <target>/.claude/songs
```

`build.sh` monta skills/commands/agents/settings.json e o `CLAUDE.md` (concatenado dos fragmentos).

### N4. Remover skills não selecionadas

Para cada skill opcional **não** selecionada:

```bash
rm -rf <target>/.claude/skills/<skill>     # to-prd | to-issues | langchain-agentic | event-driven-arch
```

Usar Edit tool para remover as linhas correspondentes em `<target>/.claude/CLAUDE.md`.
Se ambas `to-prd` e `to-issues` forem removidas, remover também a subseção `### Workflow (opcional)`.
Se ambas as backend skills forem removidas, remover a subseção final (`### Python` / `### Backend (Python/FastAPI)`).

### N5. Confirmar

Reportar: destino, stack, skills incluídas, skills removidas.

---

## Fluxo: Atualizar

Preserva customizações existentes. Sincroniza skills contra um build fresco de `src/`.

### U1. Detectar stack base

```bash
ls <target>/.claude/skills/
```

- Tem `event-driven-arch` ou `langchain-agentic` → `py` ou `fullstack` (se ambíguo, perguntar)
- Não tem nenhuma das duas → `js`

### U2. Montar referência fresca e comparar

```bash
./build.sh <stack> /tmp/setup-claude-ref
diff <(ls /tmp/setup-claude-ref/skills) <(ls <target>/.claude/skills)
```

Apresentar ao usuário:
- **Novas** (na referência, não no projeto)
- **Removidas** (no projeto, não na referência)
- **Presentes** em ambos: não tocar

### U3. Confirmar ações

AskUserQuestion (multi-select):
- **Skills novas — adicionar?**
- **Skills ausentes da referência — remover?**

### U4. Executar

```bash
cp -r /tmp/setup-claude-ref/skills/<skill> <target>/.claude/skills/<skill>   # adicionar
rm -rf <target>/.claude/skills/<skill>                                       # remover
```

Usar Edit tool para atualizar as referências de skills no `<target>/.claude/CLAUDE.md`
(adicionar linhas das novas, remover as das removidas). Depois: `rm -rf /tmp/setup-claude-ref`.

### U5. Confirmar

Reportar: skills adicionadas, skills removidas, CLAUDE.md atualizado.
