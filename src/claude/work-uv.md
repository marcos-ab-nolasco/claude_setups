### Installing deps with uv
1. Note whether `uv.lock` exists, then `uv sync`. Dev deps under `[project.optional-dependencies]` need `--extra dev`; a `[dependency-groups]` dev group is installed by default.
2. `uv sync` failing on a GitLab git dep with `HTTP Basic: Access denied` / `Authentication failed`: the error misleads, the token is fine. Run `uv lock --upgrade`, then `uv sync` again. When `uv.lock` is tracked in git, the upgrade rewrote a committed file: leave it out of your commits unless the task is a dependency upgrade.
3. Still failing (typically a `.venv` that uv did not make: no `uv = ` line in `.venv/pyvenv.cfg`; keep that `.venv` as it is): undo steps 1–2 on the lock, deleting a `uv.lock` they created or running `git checkout -- uv.lock` on a tracked one. Then install with the repo's own script under `scripts/` (e.g. `install_requirements.sh`), which knows the requirements paths. No such script: stop and report the error.

