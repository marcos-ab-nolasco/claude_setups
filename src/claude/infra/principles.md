## Principles
- Declarative & idempotent — re-applying a config changes nothing
- Secrets out of git — credentials live in `.env`, only `.env.example` is committed
- Pin versions — explicit image/chart tags, never `:latest`
- Least exposure — internal networks by default; expose only the entry point
- Observability of the observability — the stack monitors itself (self-scrape, deadman alerts)
- Validate before commit — `docker compose config`, `promtool`, `amtool`, `yamllint`
- Readability over cleverness
