# Changelog

Registro das mudanças desta biblioteca de configs `.claude/`. As skills são um fork
markdown-local do repositório de skills do Matt Pocock (vendorizado em `cool_repos/skills`).
A fonte única é `src/`; as árvores `.claude_*` são geradas por `./build.sh`.

## [Não lançado]: branch `chore/sync-upstream-skills-v2`

Base: `main` @ `7dcdcf3`. Upstream sincronizado até `5863806` (mattpocock/skills).

### Estado atual (2026-11-18)

**Árvores geradas:** `.claude_py`, `.claude_js`, `.claude_fullstack`, `.claude_infra`.
`./build.sh --check` passa nas quatro.

| Camada | Skills |
|---|---|
| `_core` (32, todos os stacks) | caveman, codebase-design, code-review, contraexemplo, diagnosing-bugs, domain-modeling, grilling, grill-me, grill-with-docs, handoff, implement, implement-spec, improve-codebase-architecture, mr, pr, prototype, research, resolving-merge-conflicts, retro, revenue-centric-design, tdd, teach, thermo-nuclear-code-quality-review, to-questionnaire, to-spec, to-tickets, trim, wait-what, wayfinder, wizard, writing-for-agents, zoom-out |
| `_backend` (py + fullstack) | event-driven-arch, langchain-agentic |
| `_py` / `_js` / `_fs` | overlays de `tdd` (`mocking.md`, `tests.md`) |
| `_infra` | validating-configs |

Não há mais `commands/` nem `agents/` (removidos em `9b0247c`).

**Forks deliberados em relação ao upstream** (não "corrija" na direção do upstream):

- **Workflow markdown-local.** `to-spec`, `to-tickets`, `implement`, `implement-spec`, `wayfinder` e `code-review` usam `docs/issues/` em vez de um issue tracker.
- **Glossário `CONTEXT.md`.** O upstream renomeou para `GLOSSARY.md` / `GLOSSARY-MAP.md`. Nós mantemos `CONTEXT.md` / `CONTEXT-MAP.md` / `CONTEXT-FORMAT.md` porque cerca de 10 projetos consumidores já usam esse nome. Exceção: `teach/GLOSSARY-FORMAT.md` é outro conceito (o glossário do aprendiz) e fica como está.
- **`grilling`.** Mantém um parágrafo próprio: as perguntas enumeráveis passam pelo AskUserQuestion.
- **`implement`.** Faz 1 ticket por invocação, com um commit por fatia.
- **`code-review`.** Os dois sub-agents recebem uma **rigor bar** própria: tentar derrubar o achado antes de reportar, seguir o dado até a origem, conferir nomes na fonte, perguntar como a próxima mudança quebra o código e pesquisar em vez de devolver dúvida.
- **Skills que o upstream apagou e nós mantemos:** `caveman`, `zoom-out`, `resolving-merge-conflicts`.
- **Skills só nossas:** `revenue-centric-design`, `thermo-nuclear-code-quality-review`, `trim`, `mr`, `contraexemplo`, `event-driven-arch`, `langchain-agentic`, `validating-configs`.
- **Sem equivalente aqui:** `ask-matt`, `setup-matt-pocock-skills`, `triage`, `misc/*` e `in-progress/*` do upstream.

### Skill `mr`

- **`mr`** (user-invoked): a variante GitLab do `pr`. Lê o template em `.gitlab/merge_request_templates/` (o `Default.md`, ou o único arquivo da pasta) e preenche o template com o diff até o branch alvo. Põe no corpo três coisas: uma view, a evidência (antes e depois) e o merge danger. Depois roda o `trim`, reescreve a prosa em português (ASD-STE100 + Zinsser), faz o push sem force e abre o MR como **draft**. Se o branch já tem MR aberto, a skill troca só a descrição. Veio de uma cópia local de projeto, sem mudanças. Entra no `_core`, então vale para os quatro stacks.

### Skills privadas no `setup-claude`

- **`private/`** (no `.gitignore`): skills que não podem ser publicadas ficam em `private/<grupo>/skills/`, com git próprio e sem remote. O `build.sh` e as árvores `.claude_*` não as incluem.
- **`setup-claude`** as oferece só em projeto pessoal e as liga por link simbólico, com o link no `.git/info/exclude` do alvo. O fluxo de atualizar não as trata como removidas.

### Skill `contraexemplo`

- **`contraexemplo`** (user-invoked): trata uma regra de negócio que chega pronta (ticket, áudio, planilha) como hipótese e tenta derrubá-la. Ela fixa a regra como fórmula sobre campos conferidos na fonte e nomeia o invariante do domínio sem usar palavras da regra. Depois deriva as condições em que regra e invariante coincidem e calcula um contraexemplo com números para cada condição. Reporta quem perde e o teste que separa a regra do invariante. Funciona antes ou depois da implementação.
- O exemplo canônico (`exemplo.md`) é um caso inventado: reembolso de viagem com subtetos. Ele mantém a forma do erro que ensina: a regra reconstrói um total a partir de colunas de excesso, só iguala o invariante quando nenhuma faixa estourou ou nenhuma tem folga, e os testes originais nunca saíam dessa condição.
- A skill é agnóstica: o exemplo e as listas de fontes não citam dono, projeto, ticket ou pacote interno. O glossário é procurado em `CONTEXT.md`, como na `domain-modeling`.

### Formato `AGENTS.md` no `setup-claude`

- **`./build.sh --agents-md <stack> <out>`**: monta o `.claude/` sem `CLAUDE.md` (apaga um antigo) e imprime no stdout as seções do build para o `AGENTS.md`: `## Git Workflow`, `## Work conventions` e `## Behavior`. Princípios, padrões de stack e o catálogo de skills ficam de fora: as convenções vêm do código e da config do projeto, e a descrição de cada skill já a apresenta. As árvores `.claude_*` e o `--check` não mudam.
- **`setup-claude`** detecta o formato atual e, sem ele, pergunta (`agents` ou `claude`). O Claude Code só carrega o `AGENTS.md` quando o projeto não tem `CLAUDE.md`, então o formato `agents` nunca gera um, e o passo 3 acusa o conflito quando os dois existem. O passo N7 compõe o `AGENTS.md` com ponteiros (docs de escopo, ADRs, glossário), guardas (o que publica, cobra ou age numa conta externa), convenções que a config não mostra e a convenção de commits do histórico. Num `AGENTS.md` existente, preserva as seções do projeto e troca só as do build.
- **Glossário no formato `agents`**: o que existir; sem nenhum, `GLOSSARY.md`. Nome diferente de `CONTEXT.md` ganha uma linha de alias no `AGENTS.md`, e as skills continuam com `CONTEXT.md`.
- **Fluxo de atualizar** compara também a seção `## Behavior`, nos dois formatos. Projetos gerados antes da volta do texto do Karpathy aparecem com divergência nessa seção.
- **Correção**: o snippet que comparava a `## Work conventions` usava `"$1"`, e a substituição de argumentos da skill trocava esse `$1` por uma palavra do argumento. Os snippets agora não usam parâmetros posicionais.

### Seção `## Work conventions` no CLAUDE.md gerado

Portada de um CLAUDE.md pessoal de terceiro. Só entrou o que o agente não descobre olhando o repo. O resto era ferramenta pessoal do autor: hub de tasks, chat, crons, scripts, memória externa, métricas e um mapa de fluxo de domínio.

- **`src/claude/work.md`** (todos os stacks), logo após `## Git Workflow`:
  - commits `tipo(escopo): resumo` em inglês, sem trailer de IA;
  - semver (`z` só dado, `Y` qualquer lógica, inclusive `fix`);
  - 1 bump por MR em commit próprio, com fix de review em commit novo;
  - na review, versão só é achado sem bump ou com nível errado, e pin de dep pela branch do MR é deliberado;
  - higiene entre repos (`origin/main` depois de `fetch`, path absoluto, instalar a dep interna e ler o código).
- **`src/claude/work-uv.md`** (`py` e `fullstack`): ordem de instalação das deps.
  1. `uv sync`, com `--extra dev` quando o dev é extra.
  2. No `HTTP Basic: Access denied` de dep git, `uv lock --upgrade` + `uv sync`, sem commitar o lock quando ele é versionado.
  3. Se ainda falhar (o caso típico é um `.venv` que o uv não criou, e ele não é recriado):
     - desfazer no lock o que os passos 1 e 2 fizeram: apagar o `uv.lock` que eles criaram, ou `git checkout` no versionado;
     - instalar pelo script do próprio repo em `scripts/`;
     - sem script, parar e reportar.

  Substitui a receita original (`uv pip sync` do requirements), que deixava o `.venv` fora do `uv.lock` e não cobria repos só com `uv.lock`.
- **`behavior.md`**: volta ao texto literal das diretrizes do Karpathy (seções 1–4), sem o preâmbulo e o rodapé, que falam com o leitor humano. A versão encurtada tinha perdido os testes checáveis ("every changed line should trace directly to the user's request", "would a senior engineer say this is overcomplicated?"), o "loop until verified", a linha de calibração para tarefas triviais e os títulos-guia. Também tinha trocado "no error handling for impossible scenarios" por "no error handling that wasn't requested", o que proíbe tratar falhas possíveis. Acréscimo nosso, fora da numeração: `### Naming`, nomes por extenso (`key`, não `k`).
- **`setup-claude`**: o host do remote decide (`gitlab.com` = trabalho; outro host = pessoal; sem remote, pergunta). Em projeto pessoal, remove a seção `## Work conventions`. No fluxo de atualizar, compara a seção com a do build.
- **Ficou de fora de propósito:**
  - "não pushar nunca", que contradiz o passo 5 da `mr`;
  - validar sempre na imagem Docker;
  - o estilo de resposta do autor, que é preferência pessoal.

### Sync upstream `84fdeff` → `5863806` (`99790ee`, 135 commits)

#### Adicionado

- **`implement-spec`** (user-invoked): implementa a spec inteira. Usa 1 sub-agent por ticket, cada um na sua worktree, e faz merge numa branch de integração seguindo a fronteira do grafo de tickets. Termina com `/code-review`. A skill foi traduzida do tracker para `docs/issues/`:
  - a fronteira são os tickets com `status: ready` cujos `blocked_by` estão todos `done`;
  - só tickets `type: AFK` vão para sub-agents, e os HITL voltam para o usuário;
  - o merger marca o ticket com `status: done`;
  - o PR draft só é aberto se o usuário pedir.
- **`pr`** (model-invoked): template de descrição de PR com Summary (diagrama ou diff-sketch), Evidence (antes e depois) e Merge Danger (se a mudança é reversível e o raio de impacto). Inclui `CREDITS.md`.
- **`retro`** (user-invoked): retrospectiva de uma sessão de agente. Propõe melhorias no ambiente: navegação, checks automáticos, coding standards, CLAUDE.md e economia de tools. Mantém o nome do upstream mesmo com o `/retro` do gstack, porque o gstack vai ser desinstalado.
- Os catálogos foram atualizados: `src/claude/skills-common.md` lista as 3 skills novas, e `setup-claude` coloca `implement-spec` no grupo de workflow opcional.

#### Corrigido

- **`diagnosing-bugs`:** a Fase 6 mandava chamar `/improve-codebase-architecture`, que é user-invoked, então a chamada falhava. O hand-off foi removido e a fase agora se chama "Cleanup" (upstream `1dab982`).

#### Alterado: re-copiados do upstream (com `GLOSSARY→CONTEXT` aplicado)

- **`codebase-design`:** os sub-agents do design-it-twice começam com contexto novo.
- **`domain-modeling`:** trigger novo (falar de terminologia, editar `CONTEXT.md` ou ADR).
- **`improve-codebase-architecture`:** chamadas no formato `Call the Skill tool with "x"`; sub-agent com contexto novo.
- **`wait-what`:** em repos com vários contextos, segue o `CONTEXT-MAP.md` até o `CONTEXT.md` certo.
- **`wizard`:** correções no `template.sh` (readline, aspas no `.env`, symlinks, EOF, aviso do opener).
- **`teach`:** os caminhos do workspace partem do diretório onde `/teach` rodou; a resposta certa do quiz muda de posição.
- **`research`:** o agente de background começa com contexto novo.
- **Só estilo** (sem travessão, chamadas explícitas ao Skill tool): `grill-me`, `grill-with-docs`, `prototype/{LOGIC,UI}.md`, `to-questionnaire`, `writing-for-agents` (inclusive o espelho em `.claude/skills/`) e `diagnosing-bugs/scripts/hitl-loop.template.sh`.

#### Alterado: merge manual em forks

- **`diagnosing-bugs`:** rebaseada no upstream, mantendo a descrição local. Ganhou um passo: quando o vermelho é forçado por mutação, um `diff` contra uma cópia limpa prova que a mutação entrou.
- **`code-review`:**
  - sub-agents começam com contexto novo;
  - as duas chamadas saem juntas, em foreground;
  - o eixo Standards procura todos os arquivos de padrões (`CODING_STANDARDS.md` e `CONTRIBUTING.md` são obrigatórios quando existem).
- **`grilling`:** rebaseada no upstream (`---` entre as perguntas, cada pergunta escrita para "sim" aceitar a recomendação, sub-agent de fatos com contexto novo). O parágrafo do AskUserQuestion foi reinserido depois do bloco de formato.
- **`tdd`:** cada seam proposto ganha uma linha dizendo o que ele pega e o que deixa passar; o ponteiro para `codebase-design` virou chamada ao Skill tool.
- **`implement`:** diz o título do ticket antes de começar e pergunta se a referência for ambígua; `/tdd` virou chamada ao Skill tool.
- **`handoff`:** ordem para achar o diretório temporário (`$TMPDIR`, senão `/tmp`, e `%TEMP%` no Windows); a seção "suggested skills" nomeia skills para o Skill tool.
- **`wayfinder`:** os sub-agents de research começam com contexto novo. O ticket é resolvido pelo `type` do frontmatter, porque o corpo nunca diz o tipo.
- **`to-tickets`:** a linha final aponta para `/implement-spec` como alternativa paralela ao `/implement`.

#### Ignorado de propósito

- O rename `CONTEXT.md` → `GLOSSARY.md` e a remoção de `resolving-merge-conflicts`.
- Mecânica de tracker em `to-spec`, `to-tickets` e `wayfinder` (labels, sub-issues, PR de research).
- Remoção de travessões dentro dos forks.
- `chief-of-staff` e `software-factory` (ainda `in-progress`), `agents/openai.yaml` e o empacotamento de plugin.

### Commits da branch (`main..HEAD`)

- `99790ee` Sync com upstream `5863806`: entram `implement-spec`, `pr` e `retro`; `diagnosing-bugs` perde o hand-off quebrado da Fase 6; merges manuais nos forks.
- `759118a` **grilling:** responde as perguntas enumeráveis da fronteira pela UI do AskUserQuestion (fork deliberado).
- `d8a6236` **grill-me / grill-with-docs:** descrições voltam a ser iguais às do upstream.
- `9b0247c` Remove commands e agents que o upstream aposentou (`investigate*`, `open-pr`, `create-feature`, `review-*`, `code-reviewer`, `api-contract-checker`, `reviewing-code`). `trim` vira skill.
- `8eff726` Sync com upstream `84fdeff`:
  - `writing-great-skills` vira `writing-for-agents`;
  - entram `wizard`, `wait-what` e `to-questionnaire`;
  - `grilling` passa a perguntar em rounds de fronteira;
  - `diagnosing-bugs` ganha a seção Redact.
- `7a04b66` Sync com upstream `369c264`:
  - rename de "design tree" para "decision tree";
  - `grilling` generalizado;
  - `wayfinder` passa a usar tickets de decisão;
  - `improve-code-arch-md` é removida.
- `f7bd517` O grupo de workflow vira o pipeline completo (`grill-with-docs` → `to-spec` → `to-tickets` → `implement`). `implement` faz 1 ticket com commit por fatia.
- `8b4e6b7` Sync com upstream: rename para `to-spec` / `to-tickets`, e entram `wayfinder`, `implement` e `code-review`.
