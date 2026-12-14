#!/usr/bin/env bash
#
# build.sh — assemble the .claude_* config trees from the single source in src/.
#
# src/ is the ONLY place to edit. The .claude_py / .claude_js / .claude_fullstack
# trees are GENERATED artifacts (committed so `cp -r .claude_py ~/.claude` keeps
# working). Never hand-edit a generated tree — edit src/ and re-run this script.
#
# Layers (see src/): _core is shared by all; later layers override earlier ones
# per-file (e.g. _fs/commands/open-pr.md overrides the _core copy for fullstack).
#
#   py        = _core + _backend + _py
#   js        = _core + _js
#   fullstack = _core + _backend + _fs
#   infra     = _core + _infra
#
# Usage:
#   ./build.sh                 regenerate all committed trees
#   ./build.sh <stack> <out>   assemble one stack into <out> (used by setup-claude)
#                              stack ∈ {py, js, fullstack, infra}
#   ./build.sh --agents-md <stack> <out>
#                              same, minus CLAUDE.md (a stale one is removed);
#                              prints the base AGENTS.md sections to stdout
#   ./build.sh --check         build to temp dirs, diff vs committed trees;
#                              exit 1 on any drift (source of truth guard)
#
set -euo pipefail
cd "$(dirname "$0")"

SRC=src
MANAGED=(skills commands agents songs settings.json CLAUDE.md)  # build owns these

layers_for() {
  case "$1" in
    py)        echo "_core _backend _py" ;;
    js)        echo "_core _js" ;;
    fullstack) echo "_core _backend _fs" ;;
    infra)     echo "_core _infra" ;;
    *) echo "unknown stack: $1" >&2; return 1 ;;
  esac
}

# CLAUDE.md is one file, so it is assembled by concatenating ordered fragments
# from src/claude/ (shared blocks stored once; stack-specific under py/js/fs/).
# work (+ work-uv on Python stacks) is the `## Work conventions` section: in
# every build, stripped by setup-claude from personal (non-GitLab) targets.
claude_frags_for() {
  case "$1" in
    py)        echo "py/git-workflow work work-uv behavior py/principles python-patterns skills-common py/skills-tail" ;;
    js)        echo "js/git-workflow work behavior js/principles nextts-patterns skills-common" ;;
    fullstack) echo "fs/project-structure fs/git-workflow work work-uv behavior fs/principles python-patterns nextts-patterns skills-common fs/skills-tail" ;;
    infra)     echo "infra/git-workflow work behavior infra/principles infra-patterns skills-common infra/skills-tail" ;;
    *) return 1 ;;
  esac
}

# AGENTS.md mode: the project's instructions live in <project>/AGENTS.md, which
# Claude Code loads only when the project has no CLAUDE.md. The build emits just
# the generic sections; setup-claude adds the project's own. Principles, stack
# patterns and the skills list stay out: conventions come from the project's own
# code and config, and each skill's description already lists it.
agents_frags_for() {
  case "$1" in
    py)        echo "py/git-workflow work work-uv behavior" ;;
    js)        echo "js/git-workflow work behavior" ;;
    fullstack) echo "fs/git-workflow work work-uv behavior" ;;
    infra)     echo "infra/git-workflow work behavior" ;;
    *) return 1 ;;
  esac
}

tree_for() {
  case "$1" in
    py)        echo ".claude_py" ;;
    js)        echo ".claude_js" ;;
    fullstack) echo ".claude_fullstack" ;;
    infra)     echo ".claude_infra" ;;
    *) return 1 ;;
  esac
}

# assemble <stack> <outdir> [claude|agents]
assemble() {
  local stack="$1" out="$2" mode="${3:-claude}" layer
  mkdir -p "$out"
  for m in "${MANAGED[@]}"; do rm -rf "${out:?}/$m"; done
  for layer in $(layers_for "$stack"); do
    cp -rf "$SRC/$layer/." "$out/"
  done
  [[ "$mode" == claude ]] || return 0
  local frag
  : > "$out/CLAUDE.md"
  for frag in $(claude_frags_for "$stack"); do
    cat "$SRC/claude/$frag.md" >> "$out/CLAUDE.md"
  done
}

if [[ "${1:-}" == "--check" ]]; then
  rc=0
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  for stack in py js fullstack infra; do
    out="$tmp/$(tree_for "$stack")"
    assemble "$stack" "$out"
    if ! diff -rq "$(tree_for "$stack")" "$out" >/dev/null 2>&1; then
      echo "DRIFT: $(tree_for "$stack") differs from src/ build:"
      diff -rq "$(tree_for "$stack")" "$out" || true
      rc=1
    else
      echo "ok: $(tree_for "$stack") matches src/"
    fi
  done
  exit $rc
fi

if [[ "${1:-}" == "--agents-md" ]]; then
  if [[ -z "${2:-}" || -z "${3:-}" ]]; then
    echo "usage: ./build.sh --agents-md <stack> <out>" >&2
    exit 2
  fi
  frags="$(agents_frags_for "$2")" || { echo "unknown stack: $2" >&2; exit 1; }
  assemble "$2" "$3" agents
  for frag in $frags; do cat "$SRC/claude/$frag.md"; done
  echo "assembled '$2' into $3 without CLAUDE.md; base AGENTS.md on stdout" >&2
  exit 0
fi

if [[ -n "${1:-}" && -n "${2:-}" ]]; then
  assemble "$1" "$2"
  echo "assembled '$1' into $2"
  exit 0
fi

# default: regenerate all committed trees
for stack in py js fullstack infra; do
  assemble "$stack" "$(tree_for "$stack")"
  echo "built $(tree_for "$stack")"
done
