---
name: reviewing-code
description: Config review checklist and output format for infra/observability changes. Use when reviewing PRs, commits, or diffs to compose/Prometheus/Grafana/Alertmanager/Nginx config, or user says "review this", "check this config", "looks good?", "LGTM?".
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
