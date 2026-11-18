### uv and internal git deps
`uv sync`, `uv run` or `uv pip install -e .` failing on a GitLab dep with `HTTP Basic: Access denied` / `Authentication failed` is a uv bug; the token is fine. With `requirements/requirements-dev.txt` in the repo:

```bash
uv venv
uv pip sync requirements/requirements-dev.txt   # every dep, git ones included
uv pip install -e . --no-deps                   # the package itself, no re-resolve
```

A repo with only `uv.lock` has no such file, and `uv export` drops the embedded credentials: stop and report the error.

