# Claude Code Configurations

A curated, multi-stack library of `.claude/` configurations. Four setups —
**Python/FastAPI**, **Next.js/TypeScript**, **Fullstack** (both), and
**Infra/observability** (Docker Compose + Prometheus/Grafana/Alloy/Nginx, no app
code) — each with its own `CLAUDE.md`, `skills/`, and `settings.json`.

The skills are a markdown-local fork of Matt Pocock's *Skills For Real Engineers*.

## Quick Start

Copy the tree matching your stack into a project:

```bash
cp -r .claude_py/        <project>/.claude   # Python / FastAPI
cp -r .claude_js/        <project>/.claude   # Next.js / TypeScript
cp -r .claude_fullstack/ <project>/.claude   # Fullstack (Python + Next.js)
cp -r .claude_infra/     <project>/.claude   # Infra / observability (Docker + YAML)
```

Or use the **`setup-claude`** skill from this repo's own config — it asks for the
project type, the instructions format and optional skills, then assembles the config
into your target (and can later resync skills into an existing `.claude/`). The
instructions go either to `.claude/CLAUDE.md` (full: stack patterns + skill catalog)
or to a lean root `AGENTS.md` (project pointers and guards + git + behavior), which
Claude Code loads only when the project has no `CLAUDE.md`.

The skill catalog for each stack lives in that tree's `CLAUDE.md` (the `## Skills`
section) — that's the source of truth, not this README.

## Architecture: one source, three generated trees

The `.claude_*` directories are **generated artifacts**. The single source of
truth is `src/`, organized as layers that compose into each tree:

```
src/
  _core/      shared by all stacks (the ~90% that was duplicated)
  _backend/   langchain-agentic, event-driven-arch   (py + fullstack)
  _py/  _js/  _fs/  _infra/   per-stack variants & uniques
  claude/     CLAUDE.md fragments (shared blocks stored once + per-stack bits)

  py        = _core + _backend + _py
  js        = _core + _js
  fullstack = _core + _backend + _fs
  infra     = _core + _infra
```

Later layers override earlier ones per file, so a single file can be shared in
`_core` and overridden in one overlay (e.g. fullstack's `open-pr.md`). `CLAUDE.md`
is concatenated from ordered fragments under `src/claude/`.

### Editing — the one rule

> **Edit `src/`, never a `.claude_*` tree.** The trees are build output.

```bash
# 1. edit the relevant file under src/
# 2. regenerate the committed trees
./build.sh
# 3. confirm nothing else drifted, then commit src/ + the trees together
./build.sh --check        # exits non-zero if any tree differs from src/
```

`build.sh` modes:

| Command | Effect |
|---|---|
| `./build.sh` | regenerate all committed trees from `src/` |
| `./build.sh <stack> <dir>` | assemble one stack (`py`/`js`/`fullstack`/`infra`) into `<dir>` |
| `./build.sh --agents-md <stack> <dir>` | same, without `CLAUDE.md`; prints the base `AGENTS.md` sections to stdout |
| `./build.sh --check` | build to temp, diff vs committed trees; non-zero on drift |

Run `./build.sh --check` before committing (or wire it into a pre-commit hook /
CI) so the generated trees can never silently diverge from the source.

## Philosophy

Opinionated and actionable over vague:

- ❌ "Write clean code" → ✅ "No `any`; mypy strict with Pydantic models"
- ❌ "Test thoroughly" → ✅ "TDD: red → green → refactor"
- ❌ "Handle errors" → ✅ "Custom exceptions with context, structured logging"

Skills stay concise and referential; each `CLAUDE.md` carries only rules Claude
won't infer on its own.
