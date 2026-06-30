## Infra Patterns
Compose: pin image tags (no `:latest`), set `mem_limit`/`cpus` and `restart: unless-stopped`, add `healthcheck`, prefer named volumes over bind mounts for state. Internal `networks` by default — publish a port only for the single entry point.
Secrets: never commit credentials. `.env` (gitignored) + committed `.env.example`; interpolate via `${VAR}`. Containers that read env at runtime (Alloy `env()`, Nginx templates) need a restart after `.env` changes.
Validate before commit: `docker compose config` (syntax + interpolation), `yamllint -c yamllint.yml .`, `promtool check config/rules`, `amtool check-config`, `alloy fmt`/`validate`, `nginx -t`.

Prometheus: identity via `external_labels` (cluster/region), not per-target. Set `scrape_interval`+`scrape_timeout`; keep cardinality low (drop noisy labels with `metric_relabel_configs`). Recording rules for expensive queries; alerting rules with a `for:` debounce and a `severity` label. One isolated instance + volume per tenant when isolation matters.
Alertmanager: `route` tree groups by a stable label (`alertname`, `cluster`); `group_wait`/`group_interval`/`repeat_interval` tuned per severity; `inhibit_rules` so a critical mutes its warnings. Add a deadman's-switch alert (always firing) to detect a dead pipeline. Receiver secrets via `*_file` or env, never inline.
Grafana: provision everything as code — datasources + dashboard providers under `provisioning/`, dashboards as JSON in git. No manual UI edits (they vanish on redeploy). Grafana talks to Prometheus over the internal network, bypassing the proxy.
Alloy: declarative pipeline (`prometheus.scrape` → `prometheus.relabel` → `prometheus.remote_write`); read config with `env()` at runtime; `relabel` rules attach identity labels to every metric.
Nginx: single entry point with basic auth (`htpasswd`); maps a port/path to each backend; run `nginx -t` before any reload.
YAML: 2-space indent, no tabs; anchors/aliases (`&x`/`*x`) for repeated blocks; lint with the repo's `yamllint.yml`.
