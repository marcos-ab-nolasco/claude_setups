## Work conventions

### Commits and version
- Subject `type(scope): summary`, scope required, all in English: `fix(auth): retry the token refresh once before failing`.
- The message describes the change and nothing else: no `Co-Authored-By` trailer, no AI attribution.
- Semver `x.Y.z`. `z`: data only (a message text, a setting value, an item in a list or map). `Y`: any logic (a new branch, a condition, error handling) or more than a few lines, `fix` commits included. `x`: an app-wide change, rare. Torn between `z` and `Y`: `Y`.
- One bump per MR, in its own commit: `build(version): bump version to X.Y.Z`. Review-fix rounds add new commits on top, with no amend and no second bump.
- In review, version is a finding only when the MR has no bump or the bump level misreads the change. Collisions with `main` or another open MR are team practice: whoever merges later rebumps.
- A dep pinned to its own MR branch (`some-lib @ git+https://...@feat/...`) is deliberate. It is a finding only when the branch is wrong or the commit is missing.

### Across repos
- Before stating what another repo does, `git -C <repo> fetch` and read `origin/main`: local checkouts lag months behind.
- Link a file in another repo by its absolute path, at the local checkout's line. If that spot differs from `origin/main`, say so.
- An internal package (a dependency built from another repo of the team) missing from `.venv` whose code would change your conclusion: install it and read the real code. For another branch's version, use a worktree of `origin/<branch>` outside the checkout. Report "could not check" only after the install fails, naming what failed.

