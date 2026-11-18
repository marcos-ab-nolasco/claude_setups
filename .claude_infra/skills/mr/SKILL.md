---
name: mr
description: "Write the MR body from the project template and open the MR on GitLab as draft."
disable-model-invocation: true
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

Run the steps in order. The **template** is the skeleton of the body: its headings, their order, and its checklist lines stay as they are; you write only inside them.

## 1. Read

- Template: `.gitlab/merge_request_templates/` at the repository root (`git rev-parse --show-toplevel`). Take `Default.md`; when it is absent, take the only file there. Several files and no `Default.md`: ask which one. No template: stop and say so.
- Change: the diff and the commits from the target branch to `HEAD`. The target is the one the user names, else the remote's default branch.

Done when you can say what every changed file does in this change.

## 2. Draft

Fill every placeholder of the template from the change. Describe the change as it stands now, in the project's domain language (`CONTEXT.md`, when present).

- A placeholder whose value only the user has (a card link, a dependent MR you cannot find) stays as written.
- Tick a checklist line only when you verified it in this session.
- GitLab variables (`%{...}`) stay as written.

Three things go in the body. Each goes in the template section closest to it; when no section is close, it goes in the template's free section (notes, observations).

**View** — in the section that describes the solution. Pick the smallest view that makes the key point clear, next to the short text it supports:

| The point is | Show |
| --- | --- |
| logic, an algorithm, a state change | pseudocode |
| runtime control flow | call tree |
| file responsibility, a broad refactor | shallow file tree |
| interaction or data flow between components | Mermaid sequence diagram |
| what changes inside a shape that already exists | `diff` of any view above |
| a block that is mostly new, or a shape to copy | the whole block |

Keep only the calls, files, states, and boundaries the reviewer needs. One view is usual; several are rare.

**Evidence** — proof that the change works, as a before and an after. A screenshot when the change is visual; else execution: the exact test that failed and now passes, or console output.

**Merge danger** — two lines:

- **Door:** one-way or two-way. Cheap to roll back is two-way; a destructive or hard-to-reverse change is one-way.
- **Blast radius:** one word for the scope of impact, then the ramifications worth naming (broken consumers, changed contracts, data).

Done when no placeholder you can fill is left and all three are in the body.

## 3. Trim

Run the `trim` skill on the prose you wrote. Views, evidence output, and the template's own lines are outside the cut.

## 4. Rewrite

Rewrite the prose in Brazilian Portuguese under two disciplines:

- **ASD-STE100**: one idea per sentence, at most 20 words; active voice; one word for one meaning, the same word every time; verbs in place of nominalisations.
- **Zinsser**: cut every word that does no work; prefer the plain word; write for a reader who was not in the room.

Code, identifiers, and domain terms keep their spelling.

Done when every sentence you wrote passes both.

## 5. Publish

1. Push the current branch to its remote, without force. A rejected push: stop and report.
2. The branch has an open MR: replace its description. Else create the MR as **draft** against the target, with a title in the project's commit convention.

Done when you print the MR URL and GitLab shows it as draft.
