---
name: reviewing-code
description: Config review checklist for infra/observability changes (compose/Prometheus/Grafana/Alertmanager/Nginx) — the stack-specific standards source the /code-review skill's Standards axis consults. Use when /code-review needs the stack checklist, or for a quick standalone checklist pass over a diff.
---

# Config Review Standards

## Checklist
- [ ] **Secrets**: No credentials/tokens in tracked files; new vars added to `.env.example`; `.env` stays gitignored
- [ ] **Pinning**: Images/charts use explicit tags, never `:latest`
- [ ] **Exposure**: Only the intended entry point publishes a port; everything else stays on the internal network
- [ ] **Resources**: New services set `mem_limit`/`cpus`, `restart:` policy, and a `healthcheck`
- [ ] **Alerts/rules**: PromQL parses, alerts have a `for:` debounce and `severity` label; routing/inhibition still covers them
- [ ] **Provisioned**: Grafana datasources/dashboards live as code under `provisioning/`, not manual UI edits
- [ ] **Validated**: Changed configs pass their validator (compose/promtool/amtool/yamllint) — see `validating-configs`

## Output Format
```
## Summary
[What changed]

## Issues
### Critical (blocks merge)
- [Issue]: [Fix]

### Suggested (improve quality)
- [Issue]: [Fix]

## Status
Approved | Minor changes | Needs work
```

## Priority
Critical (leaked secret, public exposure, broken pipeline) > High (no resource limits, unpinned image) > Medium (missing healthcheck, alert tuning) > Low (style, indentation)
