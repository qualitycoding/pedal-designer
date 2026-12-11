---
id: L-20261211T154500Z-shallow-import-push-rejected
title: A push of a merge with a shallow-fetched upstream commit is rejected until the upstream history is deepened
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Medium
tags: [tech:git, phase:implementation, kind:tooling]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T15:45:00Z
---
## Trigger
The working clone is shallow (depth 1). S-001 fetches the pinned upstream commit with `--depth=1` and merges it with `--allow-unrelated-histories`; the merge commit then has a parent whose own parents are absent.
## What went wrong
`git push` failed with `remote: fatal: did not receive expected object 1eafd8b0...` and `index-pack failed`, once with default settings and again with HTTP/1.1 and a larger `http.postBuffer`. Neither setting was the cause.
## Correction
`git fetch --depth=2000 upstream <pinned sha>` fetched the missing upstream history (171 commits). The same push then succeeded.
## Prevention rule
After fetching an upstream commit into a shallow clone, deepen it with `git fetch --depth=<n> <remote> <sha>` until `git rev-list --count <sha>` equals the upstream history length, before any push that contains a merge of it.
## Detection check
`git push --dry-run` does not catch it; `git rev-list --count <sha>` is 1 before the fix and 171 after.
## Evidence
Push output of 2026-12-11 around 15:44 UTC; branch impl-20261210T175941Z-pedal-designer, commit 2e0ae48.
