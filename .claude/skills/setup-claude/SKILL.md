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
| Infra / observability (Docker Compose, Prometheus, Grafana, Alloy, Nginx — sem código de app) | `infra` |

Skills opcionais (sempre presentes no build; removidas se não selecionadas):
grupo de workflow `grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `implement-spec` + `wayfinder`
(todos os stacks) · `langchain-agentic`, `event-driven-arch` (só `py`/`fullstack`).
O stack `infra` não tem skills opcionais de backend.

Seção `## Work conventions` do `CLAUDE.md` (fragmentos `work` + `work-uv` nos stacks Python):
sempre no build; removida se o alvo é projeto pessoal.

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

AskUserQuestion (single-select): Python / JS / Fullstack / Infra → define `stack`.
Sinal de `infra`: repo de config (Docker Compose + YAML de observabilidade) sem
manifest de linguagem (`pyproject.toml`/`package.json`/etc.).

### N2. Projeto de trabalho?

```bash
git -C <target> remote get-url origin 2>/dev/null
```

- Host `gitlab.com` → trabalho.
- Outro host (`github.com`, ...) → pessoal.
- Sem remote → AskUserQuestion (single-select): "É projeto de trabalho?" Sim / Não.

### N3. Skills opcionais

AskUserQuestion (multi-select, **todos os tipos**) — workflow em markdown local (`docs/issues/`):
- Workflow grelha→spec→tickets→implement (`grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `implement-spec`)
- Wayfinder — mapa de investigação p/ trabalho grande demais pra uma grelha (`wayfinder`)

AskUserQuestion (multi-select, skip se `js` ou `infra`) — Python ou Fullstack:
- LangChain / RAG / agents (`langchain-agentic`)
- Event-driven architecture (`event-driven-arch`)

### N4. Montar a config

```bash
./build.sh <stack> <target>/.claude
rm -rf <target>/.claude/songs
```

`build.sh` monta skills/settings.json e o `CLAUDE.md` (concatenado dos fragmentos).

### N5. Remover o que não se aplica

Projeto pessoal: Edit tool remove a seção `## Work conventions` inteira de `<target>/.claude/CLAUDE.md`,
do heading até o próximo `## `.

Para cada skill opcional **não** selecionada:

```bash
rm -rf <target>/.claude/skills/<skill>     # grill-with-docs | to-spec | to-tickets | implement | implement-spec | wayfinder | langchain-agentic | event-driven-arch
```

Usar Edit tool para remover as linhas correspondentes em `<target>/.claude/CLAUDE.md`.
Se todo o grupo de workflow (`grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `implement-spec`, `wayfinder`) for removido, remover também a subseção `### Workflow (opcional)`.
Se ambas as backend skills forem removidas, remover a subseção final (`### Python` / `### Backend (Python/FastAPI)`).

### N6. Confirmar

Reportar: destino, stack, trabalho sim/não, skills incluídas, skills removidas.

---

## Fluxo: Atualizar

Preserva customizações existentes. Sincroniza skills contra um build fresco de `src/`.

### U1. Detectar stack base

**Detecte pelo conteúdo real do projeto E pelo corpo do CLAUDE.md — nunca pelos
dirs de `skills/`** (um `fullstack` sem as backend skills opcionais é
indistinguível de `js` olhando só `skills/`).

```bash
# sinais de backend (Python)
ls <target>/pyproject.toml <target>/requirements*.txt <target>/setup.py 2>/dev/null
find <target> -maxdepth 2 -name '*.py' -not -path '*/.*' 2>/dev/null | head -1
grep -cE '^## Python Patterns' <target>/.claude/CLAUDE.md

# sinais de frontend (Next/TS)
ls <target>/package.json <target>/tsconfig.json <target>/next.config.* 2>/dev/null
grep -cE '^## Next-TS Patterns' <target>/.claude/CLAUDE.md

# sinais de infra (Docker/observability, sem manifest de linguagem)
ls <target>/docker-compose.y*ml <target>/compose.y*ml 2>/dev/null
find <target> -maxdepth 2 \( -name '*.alloy' -o -iname 'prometheus*.y*ml' -o -iname 'alertmanager*.y*ml' \) -not -path '*/.*' 2>/dev/null | head -1
grep -cE '^## Infra Patterns' <target>/.claude/CLAUDE.md
```

- Sinais de infra (compose/observability) **sem** manifest de linguagem → `infra`
- Sinais de backend **e** frontend → `fullstack`
- Só backend → `py` · só frontend → `js`
- Inconclusivo / conflitante → perguntar ao usuário (single-select Python/JS/Fullstack/Infra).

Trabalho ou pessoal: mesmo teste de remote do [N2](#n2-projeto-de-trabalho).

### U2. Montar referência fresca e comparar (CONTEÚDO, não só nomes)

```bash
./build.sh <stack> /tmp/setup-claude-ref
# diff recursivo de conteúdo — pega skills presentes em ambos com SKILL.md
# divergente ou .md órfãos (ex.: arquivos que migraram pra outra skill).
diff -rq /tmp/setup-claude-ref/skills <target>/.claude/skills
```

Comparar **nomes** só por nomes engana: skills presentes nos dois lados podem ter
conteúdo divergente. Categorizar o output do `diff -rq` em:
- **Novas** — "Only in /tmp/.../skills" (na referência, não no projeto)
- **Removidas** — "Only in <target>/..." no nível de skill (dir inteiro só no projeto)
- **Com drift** — "Files ... differ" ou `.md` órfãos dentro de uma skill presente nos dois
- **Idênticas** — não aparecem no diff: não tocar

Projeto de trabalho: comparar também a seção `## Work conventions`.

```bash
work() { awk '/^## Work conventions$/{f=1;print;next} f&&/^## /{exit} f' "$1"; }
diff <(work /tmp/setup-claude-ref/CLAUDE.md) <(work <target>/.claude/CLAUDE.md)
```

### U3. Confirmar ações

AskUserQuestion (multi-select):
- **Skills novas — adicionar?**
- **Skills ausentes da referência — remover?**
- **Skills com drift de conteúdo — atualizar pra versão atual?** (substitui o dir
  inteiro: atualiza SKILL.md e remove `.md` órfãos que migraram pra outras skills)
- **Seção `## Work conventions` ausente ou divergente — trocar pela do build?** (só projeto de trabalho)

### U4. Executar

```bash
cp -r /tmp/setup-claude-ref/skills/<skill> <target>/.claude/skills/<skill>   # adicionar
rm -rf <target>/.claude/skills/<skill>                                       # remover
rm -rf <target>/.claude/skills/<skill> && \
  cp -r /tmp/setup-claude-ref/skills/<skill> <target>/.claude/skills/<skill> # atualizar (drift)
```

Usar Edit tool para atualizar as referências de skills no `<target>/.claude/CLAUDE.md`
(adicionar linhas das novas, remover as das removidas). Seção de trabalho aceita: Edit tool
troca a `## Work conventions` do alvo pela da referência, ou insere a da referência logo após `## Git Workflow`.
Depois: `rm -rf /tmp/setup-claude-ref`.

### U5. Confirmar

Reportar: skills adicionadas, removidas, atualizadas (drift), e CLAUDE.md atualizado.
Rodar `diff -rq` de novo pra confirmar sync completo (ignorando opcionais não-selecionadas).
