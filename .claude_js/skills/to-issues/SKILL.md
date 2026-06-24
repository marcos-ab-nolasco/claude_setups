---
name: to-issues
description: Break a plan, spec, or PRD into independently-grabbable issues saved as markdown files under docs/issues/ using tracer-bullet vertical slices. Use when user wants to convert a plan into issues, create implementation tickets, or break down work into issues.
disable-model-invocation: true
---

# To Issues

Break a plan into independently-grabbable issues using vertical slices (tracer bullets).

Issues are stored as markdown files in `docs/issues/` at the repository root. Create that directory if it does not exist.

## Process

### 1. Gather context

Work from whatever is already in the conversation context. If the user passes a path to a PRD or plan file (e.g. `docs/issues/prd-foo.md`) as an argument, read its full contents first.

### 2. Explore the codebase (optional)

If you have not already explored the codebase, do so to understand the current state of the code. Issue titles and descriptions should use the project's domain glossary vocabulary, and respect ADRs in the area you're touching.

Look for opportunities to prefactor the code to make the implementation easier. "Make the change easy, then make the easy change."

### 3. Draft vertical slices

Break the plan into **tracer bullet** issues. Each issue is a thin vertical slice that cuts through ALL integration layers end-to-end, NOT a horizontal slice of one layer.

Slices may be 'HITL' or 'AFK'. HITL slices require human interaction, such as an architectural decision or a design review. AFK slices can be implemented and merged without human interaction. Prefer AFK over HITL where possible.

<vertical-slice-rules>
- Each slice delivers a narrow but COMPLETE path through every layer (schema, API, UI, tests)
- A completed slice is demoable or verifiable on its own
- Prefer many thin slices over few thick ones
- Any prefactoring should be done first
</vertical-slice-rules>

### 4. Quiz the user

Present the proposed breakdown as a numbered list. For each slice, show:

- **Title**: short descriptive name
- **Type**: HITL / AFK
- **Blocked by**: which other slices (if any) must complete first
- **User stories covered**: which user stories this addresses (if the source material has them)

Ask the user:

- Does the granularity feel right? (too coarse / too fine)
- Are the dependency relationships correct?
- Should any slices be merged or split further?
- Are the correct slices marked as HITL and AFK?

Iterate until the user approves the breakdown.

### 5. Write the issues to docs/issues/

For each approved slice, write a markdown file to `docs/issues/` using the template below. Name each file `NNNN-<kebab-title>.md`, where `NNNN` is the next unused 4-digit number (scan the existing files in `docs/issues/`; start at `0001` if the directory is empty).

Set `status: ready` in the frontmatter — these issues are considered ready for AFK agents unless instructed otherwise.

Write issues in dependency order (blockers first) so you can reference real file numbers in the `blocked_by` field.

<issue-template>
---
title: <short descriptive title>
type: AFK            # or HITL
status: ready
blocked_by: []       # e.g. [0002] — the NNNN numbers of blocking issues, or [] if none
parent: <path to the parent PRD/plan file, e.g. docs/issues/prd-foo.md — omit if none>
---

## What to build

A concise description of this vertical slice. Describe the end-to-end behavior, not layer-by-layer implementation.

Avoid specific file paths or code snippets — they go stale fast. Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it here and note briefly that it came from a prototype. Trim to the decision-rich parts — not a working demo, just the important bits.

## Acceptance criteria

- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Criterion 3

## Blocked by

- A reference to the blocking issue file (if any), e.g. `0002-foo.md`

Or "None - can start immediately" if no blockers.

</issue-template>

Do NOT modify the parent PRD/plan file.
