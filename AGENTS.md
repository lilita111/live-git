# Agent instructions: Live Git feature tracking

When committing work in a repository tracked by Live Git, use the following commit-message tag to report a feature's actual maturity:

```text
[feature:<feature-id> stage:<number>]
```

Use the exact feature ID from the repository's `.gitstage.json` registry, not its display name. IDs may contain letters, digits, underscores, dots and hyphens. If no registry exists, agree on a stable ID; recognised tags can initialise feature entries automatically.

## Stages

| Stage | Meaning |
| --- | --- |
| 0 | Not started (optional initial state) |
| 1 | Unwritten / planned |
| 2 | Partially implemented or tests failing |
| 3 | Implementation complete, tests not yet verified |
| 4 | Relevant tests passed |
| 5 | Explicitly verified by the user |

Never claim stage 4 without relevant passing tests or stage 5 without explicit user verification. Downgrade a stage when a regression warrants it. Omit tags for commits that do not change feature maturity.

## Example commit message

```text
Implement persistent KV restoration and add regression tests

[feature:dynamic-kv stage:4]
[feature:session-resume stage:3]
```

Multiple tags are supported in a single commit. Live Git reads the full commit message and updates the working `.gitstage.json` when synchronising the checked-out branch. Historical revisions are reconstructed from committed registry snapshots and subsequent tags. Manual UI edits also update the registry; commit the registry to preserve those edits in history. Do not assume that a tag itself creates a registry commit or pushes changes remotely.

Keep feature IDs consistent across branches. Report only stages supported by evidence; include test results and remaining blockers in the commit body where useful.

For other repositories using Live Git, copy these instructions into their root `AGENTS.md` (or append them to existing agent instructions).
