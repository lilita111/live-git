# Live Git

A dependency-free local Git dashboard. Requires Python 3 and Git.

```sh
GITSTAGE_REPO=/path/to/repository python3 app.py
```

Open http://127.0.0.1:8765. Select branches and commits to inspect features, history, diffs and file lists. Click a stage or add a feature to edit `.gitstage.json` in the checked-out repository. Commit this file to preserve manual changes in Git history. Tags such as `[feature:dynamic-kv stage:4]` update the working registry when the dashboard reads the checked-out branch. Other revisions are read-only and reconstruct state from committed registry snapshots and subsequent tags. Stage zero means not started.

Local prototype only: no authentication, remote fetch automation, webhook or automatic registry commits. Commit registry changes before switching branches. Do not expose the server publicly. Merge conflict policy and runtime integration tests remain pending.
