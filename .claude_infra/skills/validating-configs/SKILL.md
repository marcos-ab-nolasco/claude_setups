---
name: validating-configs
description: Validate infrastructure config (Docker Compose, Prometheus, Alertmanager, Grafana, Alloy, Nginx, YAML) with the matching tool, in a loop until every file passes. Use when editing/reviewing compose or observability configs, before committing config changes, or when the user says "validate the config", "check the prometheus/alertmanager config", "is this compose file valid", or "lint the yaml".
---

# Validating Configs

Config repos have no compiler — a typo ships silently and the stack fails to start (or worse, starts wrong). The validators below ARE the feedback loop. No config change is done until its validator runs green.

## 1. Inventory the configs

List what's present so nothing is validated by eye. Look for:

- `docker-compose.y*ml` / `compose.y*ml`
- `prometheus*.y*ml`, `rules/`, `*.rules.y*ml` (Prometheus config + alert/recording rules)
- `alertmanager*.y*ml`
- `*.alloy`, `config.alloy` (Grafana Alloy)
- `nginx*.conf`, `*.conf` under nginx
- `provisioning/` + dashboard `*.json` (Grafana)
- any other `*.y*ml`

## 2. Map each file to its validator

| Config | Validator | Notes |
| --- | --- | --- |
| Compose | `docker compose -f <f> config -q` | catches syntax + `${VAR}` interpolation; needs `.env` present |
| Prometheus config | `promtool check config <f>` | also follows `rule_files` globs |
| Prometheus rules | `promtool check rules <f>` | alert/recording rule syntax + expr parse |
| Alertmanager | `amtool check-config <f>` | route tree + receiver config |
| Alloy | `alloy fmt <f>` then `alloy validate <f>` | fmt also normalises; validate needs env vars set |
| Nginx | `nginx -t -c <f>` | run inside the nginx image if not installed locally |
| Grafana dashboards | `jq empty <f>` | valid JSON is the floor; provisioning paths must resolve |
| Any YAML | `yamllint -c yamllint.yml <f>` | use the repo's config if it has one |

If a validator binary is missing, run it via its image (e.g. `docker run --rm -v "$PWD:/w" -w /w prom/prometheus promtool check config prometheus.yml`) rather than skipping — a skipped file is an unchecked file.

## 3. Run every validator and fix

Run the mapped validator for **each** inventoried file. For every failure: read the error, fix the source config, re-run that validator. Repeat until it passes. Don't batch fixes blindly — one fix, re-run, confirm.

PromQL/alert-rule logic that parses but may be wrong: where possible add a `promtool test rules` unit test with sample series and expected alerts, rather than trusting the expression by eye.

## 4. Completion criterion — every config green

Done only when **every file from the inventory has a validator that has been run and exited 0** in this session. State the list: each file, the command run, and its result. A file you "looked at" but did not run a validator against is **not** validated — go back to step 2 and find its tool (or run it via image). If a file genuinely has no validator, say so explicitly rather than implying it passed.
