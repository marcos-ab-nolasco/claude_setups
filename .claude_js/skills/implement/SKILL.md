---
name: implement
description: "Implement ONE ticket (or spec slice) per invocation, committing slice by slice."
disable-model-invocation: true
---

Implement **one ticket per invocation**. If the user passes a ticket reference (a number like `0007` or a path), read the full ticket file from `docs/issues/`; if several are named, take the first — the rest wait for their own invocation. State the ticket's title before starting. If the reference is ambiguous, ask.

Break the ticket's work into vertical slices and work them one at a time, calling the Skill tool with "tdd" where possible, at pre-agreed seams. Run typechecking and the relevant single test files regularly as you go.

**Commit to the current branch every time a slice is complete** — one commit per slice, not one batch commit at the end.

When every slice is done, run the linter, then the full test suite.

Then offer the user a /code-review of the work. If the ticket is genuinely complete, set its frontmatter `status` to `done`.

Stop there — the next ticket starts only when the user asks for it.
