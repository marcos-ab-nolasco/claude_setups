---
name: setup-claude
description: Bootstrap or update a .claude/ directory in a target project from this library's templates, with its instructions in .claude/CLAUDE.md or in a lean root AGENTS.md. Asks about project type, instructions format and optional skills, then assembles the right config from src/ via build.sh. Use when setting up Claude Code for a new or existing project, or user says "setup claude", "init claude", "configure claude", "setup novo projeto", "inicializar projeto", "atualizar claude", "sincronizar skills", "AGENTS.md".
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

Skills privadas: `private/<grupo>/skills/` (só em branch local, sem push; pode não existir).
Só em projeto **pessoal**, qualquer stack. Entram por link simbólico, nunca por cópia: a
licença delas proíbe publicar, e o link mantém um `.venv` só. `private/*/deprecated/` não se oferece.

## Formato das instruções

| Formato | Arquivo | Conteúdo |
|---|---|---|
| `claude` | `<target>/.claude/CLAUDE.md` | completo: fragmentos do stack, padrões e catálogo de skills |
| `agents` | `<target>/AGENTS.md` | enxuto: seções do projeto + `## Git Workflow` + `## Work conventions` (trabalho) + `## Behavior` |

O Claude Code só carrega o `AGENTS.md` quando o projeto não tem `CLAUDE.md`, nem na raiz
nem em `.claude/`. No formato `agents`, qualquer `CLAUDE.md` desliga o `AGENTS.md` sem
aviso: monte com `./build.sh --agents-md`, que não gera um.

O build é dono de duas seções, nos dois formatos: `## Behavior` e `## Work conventions`
(fragmentos `work` + `work-uv` nos stacks Python). A segunda vem sempre no build e sai
quando o alvo é projeto pessoal.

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

### 3. Detectar modo e formato

```bash
ls -d <target>/.claude <target>/AGENTS.md <target>/CLAUDE.md <target>/.claude/CLAUDE.md 2>/dev/null
```

Formato atual:
- `AGENTS.md` sem nenhum `CLAUDE.md` → `agents`.
- `.claude/CLAUDE.md` sem `AGENTS.md` → `claude`.
- `AGENTS.md` **e** algum `CLAUDE.md` → conflito: o `AGENTS.md` está sendo ignorado. Diga isso ao usuário e faça a pergunta do [N3](#n3-formato-das-instruções) antes de seguir, em qualquer modo.
- Nenhum dos dois → decidido no N3.

Modo:
- **`.claude/` não existe** → [Fluxo: Setup Novo](#fluxo-setup-novo)
- **Existe** → AskUserQuestion: "`.claude/` já existe. O que fazer?"
  - "Atualizar (sincronizar skills e seções do build, preservar customizações)" → [Fluxo: Atualizar](#fluxo-atualizar)
  - "Recriar do zero (sobrescreve `.claude/`)" → [Fluxo: Setup Novo](#fluxo-setup-novo), no formato detectado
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

### N3. Formato das instruções

Pule se o passo 3 detectou o formato sem conflito. Senão, AskUserQuestion (single-select),
com a recomendada primeiro: `agents` em projeto pessoal ou quando o alvo já tem `AGENTS.md`;
`claude` em projeto de trabalho.
- "AGENTS.md na raiz (enxuto)"
- ".claude/CLAUDE.md (completo)"

### N4. Skills opcionais

AskUserQuestion (multi-select, **todos os tipos**) — workflow em markdown local (`docs/issues/`):
- Workflow grelha→spec→tickets→implement (`grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `implement-spec`)
- Wayfinder — mapa de investigação p/ trabalho grande demais pra uma grelha (`wayfinder`)

AskUserQuestion (multi-select, skip se `js` ou `infra`) — Python ou Fullstack:
- LangChain / RAG / agents (`langchain-agentic`)
- Event-driven architecture (`event-driven-arch`)

Projeto pessoal, se `ls -d private/*/skills/*/ 2>/dev/null` listar algo: AskUserQuestion
(single-select) por grupo: "Skills privadas de `<grupo>`?" Nenhuma / Todas / Escolher. Em
"Escolher", liste os nomes no texto e peça quais. Ligue as escolhidas no [N6](#n6-remover-o-que-não-se-aplica).

### N5. Montar a config

Formato `claude`:

```bash
./build.sh <stack> <target>/.claude
rm -rf <target>/.claude/songs
```

`build.sh` monta skills/settings.json e o `CLAUDE.md` (concatenado dos fragmentos).

Formato `agents`:

```bash
cp <target>/.claude/CLAUDE.md /tmp/setup-claude-old-CLAUDE.md 2>/dev/null   # vindo do claude: o N7 aproveita
./build.sh --agents-md <stack> <target>/.claude > /tmp/setup-claude-agents.md
rm -rf <target>/.claude/songs
```

`build.sh --agents-md` monta skills/settings.json, apaga um `.claude/CLAUDE.md` antigo e
imprime as seções do build (`## Git Workflow`, `## Work conventions`, `## Behavior`) para o N7.

### N6. Remover o que não se aplica

Projeto pessoal: Edit tool remove a seção `## Work conventions` inteira, do heading até o
próximo `## `, do `<target>/.claude/CLAUDE.md` (`claude`) ou do `/tmp/setup-claude-agents.md` (`agents`).

Para cada skill opcional **não** selecionada:

```bash
rm -rf <target>/.claude/skills/<skill>     # grill-with-docs | to-spec | to-tickets | implement | implement-spec | wayfinder | langchain-agentic | event-driven-arch
```

Formato `claude`: usar Edit tool para remover as linhas correspondentes em `<target>/.claude/CLAUDE.md`.
Se todo o grupo de workflow (`grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `implement-spec`, `wayfinder`) for removido, remover também a subseção `### Workflow (opcional)`.
Se ambas as backend skills forem removidas, remover a subseção final (`### Python` / `### Backend (Python/FastAPI)`).
Formato `agents`: não há catálogo de skills, basta o `rm -rf`.

Skills privadas escolhidas, uma a uma (depois do build, que recria `skills/`):

```bash
ln -sfn "$PWD/private/<grupo>/skills/<skill>" <target>/.claude/skills/<skill>
ex=$(git -C <target> rev-parse --path-format=absolute --git-path info/exclude 2>/dev/null) && \
  { grep -qxF "/.claude/skills/<skill>" "$ex" 2>/dev/null || echo "/.claude/skills/<skill>" >> "$ex"; }
```

O `info/exclude` tira o link do git do alvo. Alvo que ainda não é repo git: avise no relatório
que o link não deve ser commitado. Não entram no catálogo do `CLAUDE.md`.

### N7. Compor o AGENTS.md (só `agents`)

Escreva com a skill `writing-for-agents`: cada linha é um ponteiro com gatilho ou uma regra
que o agente não descobre olhando o repo. Leia README, `docs/`, `.gitignore`, CI, manifests
e `git log` do alvo e levante:

1. **Onde está o quê**: os docs que decidem escopo (README que indexa, SPEC, visão, roadmap),
   os ADRs em `docs/adr/` e o glossário. Use o glossário que existir (`GLOSSARY.md`,
   `CONTEXT.md`, `docs/GLOSSARIO.md`...); sem nenhum, aponte `GLOSSARY.md` na raiz. Glossário
   com nome diferente de `CONTEXT.md` ganha a linha "Quando uma skill citar `CONTEXT.md`, leia
   e escreva no `<glossário>`.": as skills mantêm `CONTEXT.md` de propósito (ver `CHANGELOG.md`).
2. **Guardas**: o que publica, cobra ou age numa conta externa (deploy no push em
   `.github/workflows/` ou `.gitlab-ci.yml`, CLI ou conta conectada, API paga) e pasta privada
   no `.gitignore`. Cada guarda nomeia a ação e a condição: "Publicar só com pedido explícito".
3. **Código**, se já houver: convenção que config e lint não mostram (idioma dos
   identificadores, classe base de erro) e o comando que define pronto (`make test`, `npm run build`).
4. **Git**: compare `git -C <target> log --format=%s -20` com o `## Git Workflow` do build. Em
   projeto pessoal cujo histórico segue outra convenção (idioma, formato), reescreva o primeiro
   bullet para descrever a do histórico; o limite de 72 caracteres e o "No Claude Code" ficam.

Monte o `<target>/AGENTS.md`:
- **Sem `AGENTS.md`**: os itens 1–3 no topo, em seções no idioma dos docs do projeto, e depois
  as seções do build (`/tmp/setup-claude-agents.md`).
- **Com `AGENTS.md`**: as seções existentes ficam. Troque ou insira `## Behavior` (e
  `## Work conventions` em trabalho) pela do build, acrescente o `## Git Workflow` só se o
  arquivo não tiver regra de commit e, dos itens 1–3, só o que falta. Seção existente que
  repete outro doc (ex.: regras copiadas da SPEC) é candidata a virar ponteiro: liste no
  relatório e mude só com o ok do usuário.
- **Vindo do `claude`**: leve ao `AGENTS.md` o que o `/tmp/setup-claude-old-CLAUDE.md` tinha
  de específico do projeto, fora o que o build gera.
- **`<target>/CLAUDE.md` na raiz** desliga o `AGENTS.md` e é do usuário: pergunte se o conteúdo
  dele vai para o `AGENTS.md` e o arquivo sai. Se ele ficar, o formato `agents` não vale: reporte.

Pronto quando os dois comandos não imprimem nada:

```bash
ls <target>/CLAUDE.md <target>/.claude/CLAUDE.md 2>/dev/null
diff -B <(awk '/^## Behavior$/{f=1;print;next} f&&/^## /{exit} f' <target>/AGENTS.md) src/claude/behavior.md
```

Depois: `rm -f /tmp/setup-claude-agents.md /tmp/setup-claude-old-CLAUDE.md`.

### N8. Confirmar

Reportar: destino, stack, formato, trabalho sim/não, skills incluídas, skills removidas e,
no `agents`, as seções escritas no `AGENTS.md` e as candidatas a ponteiro.

---

## Fluxo: Atualizar

Preserva customizações existentes. Sincroniza skills e as seções do build (`## Behavior`,
`## Work conventions`) contra um build fresco de `src/`. `<instr>` é o arquivo de instruções
do formato detectado no passo 3: `<target>/.claude/CLAUDE.md` ou `<target>/AGENTS.md`.

### U1. Detectar stack base

**Detecte pelo conteúdo real do projeto E pelo corpo do CLAUDE.md — nunca pelos
dirs de `skills/`** (um `fullstack` sem as backend skills opcionais é
indistinguível de `js` olhando só `skills/`). No formato `agents`, que não tem as
seções de padrões, só os sinais do projeto contam.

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
- **Privadas** — links para `private/` (`find <target>/.claude/skills -maxdepth 1 -type l`): saem
  como "Only in <target>", mas não são "Removidas". Já estão atualizadas: não tocar

Compare também as seções do build: `## Behavior` sempre, `## Work conventions` em projeto de trabalho.

```bash
diff -B <(awk '/^## Behavior$/{f=1;print;next} f&&/^## /{exit} f' /tmp/setup-claude-ref/CLAUDE.md) \
        <(awk '/^## Behavior$/{f=1;print;next} f&&/^## /{exit} f' <instr>)
diff -B <(awk '/^## Work conventions$/{f=1;print;next} f&&/^## /{exit} f' /tmp/setup-claude-ref/CLAUDE.md) \
        <(awk '/^## Work conventions$/{f=1;print;next} f&&/^## /{exit} f' <instr>)
```

### U3. Confirmar ações

AskUserQuestion (multi-select):
- **Skills novas — adicionar?**
- **Skills ausentes da referência — remover?**
- **Skills com drift de conteúdo — atualizar pra versão atual?** (substitui o dir
  inteiro: atualiza SKILL.md e remove `.md` órfãos que migraram pra outras skills)
- **Skills privadas ainda não ligadas — ligar?** (só projeto pessoal; pergunta do [N4](#n4-skills-opcionais), comando do [N6](#n6-remover-o-que-não-se-aplica))
- **Seção `## Behavior` ausente ou divergente — trocar pela do build?**
- **Seção `## Work conventions` ausente ou divergente — trocar pela do build?** (só projeto de trabalho)

### U4. Executar

```bash
cp -r /tmp/setup-claude-ref/skills/<skill> <target>/.claude/skills/<skill>   # adicionar
rm -rf <target>/.claude/skills/<skill>                                       # remover
rm -rf <target>/.claude/skills/<skill> && \
  cp -r /tmp/setup-claude-ref/skills/<skill> <target>/.claude/skills/<skill> # atualizar (drift)
```

Formato `claude`: usar Edit tool para atualizar as referências de skills no `<target>/.claude/CLAUDE.md`
(adicionar linhas das novas, remover as das removidas). O formato `agents` não lista skills.

Seção aceita: Edit tool troca a seção do `<instr>` pela da referência. Ausente, a
`## Work conventions` entra logo após `## Git Workflow` e a `## Behavior` entra no fim.
Depois: `rm -rf /tmp/setup-claude-ref`.

### U5. Confirmar

Reportar: skills adicionadas, removidas, atualizadas (drift) e seções do build trocadas.
Rodar `diff -rq` e os `diff -B` de novo pra confirmar sync completo (ignorando opcionais não-selecionadas).
