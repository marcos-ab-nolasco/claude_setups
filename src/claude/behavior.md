## Behavior

### Think Before Coding
- State assumptions explicitly before implementing. If uncertain, ask.
- If multiple interpretations exist, present them — don't pick silently.
- If something is unclear, stop. Name what's confusing. Ask.
- If a simpler approach exists, say so. Push back when warranted.

### Simplicity First
- Write the minimum code that solves the problem. Nothing speculative.
- No abstractions for single-use code.
- No features, configurability, or error handling that wasn't requested.
- If you wrote 200 lines and it could be 50, rewrite it.

### Surgical Changes
- Touch only what the task requires. Don't improve adjacent code.
- Match existing style, even if you'd do it differently.
- Spell names out: `key`, `message`, `rule_actions` over `k`, `msg`, `ra`.
- Remove imports/variables/functions that YOUR changes made unused.
- Don't delete pre-existing dead code unless asked — mention it instead.

### Goal-Driven Execution
Transform tasks into verifiable goals before starting:
- "Add validation" → write tests for invalid inputs, then make them pass
- "Fix the bug" → write a test that reproduces it, then make it pass

For multi-step tasks, state a brief plan with explicit verify steps:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
```

