---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets. If the user passes a ticket reference (a number like `0007` or a path), read the full ticket file from `docs/issues/`.

Use /tdd where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, use /code-review to review the work.

Commit your work to the current branch. If the work came from a ticket file in `docs/issues/`, set its frontmatter `status` to `done`.
