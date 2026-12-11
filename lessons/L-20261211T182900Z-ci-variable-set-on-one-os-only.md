---
id: L-20261211T182900Z-ci-variable-set-on-one-os-only
title: A CI step that runs on both operating systems must not read a variable that an earlier step exports for one of them only
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Low
tags: [tech:github-actions, phase:implementation, kind:ci]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T18:29:00Z
---
## Trigger
G-004 added a Windows-only Mesa step that copies two DLLs next to pluginval.
## What went wrong
The step read `$PLUGINVAL_BIN`, which the pluginval step exports on Linux only (Windows exports `PLUGINVAL`). Under `set -u` the step stopped with exit 1 and no annotation, right after its last notice, so the Mesa files were never copied and the Editor test crashed as before.
## Correction
The step now takes the folder from `PLUGINVAL`, which both systems export.
## Prevention rule
When a step reads a variable from `GITHUB_ENV`, find where it is written and on which systems; prefer a variable that every system writes.
## Detection check
`grep -n PLUGINVAL_BIN .github/workflows/ci.yml` shows only the Linux export.
## Evidence
Run https://github.com/qualitycoding/pedal-designer/runs/150196522025, head 11d523ba6c367a850fb1646f3d0d403cd94aa55e.
