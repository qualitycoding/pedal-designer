---
id: L-20261210T214000Z-amendment-introduced-windows-regression
title: A cold-read amendment put a POSIX-only command in a step that also runs on Windows
status: active
supersedes: []
recurrence_of: L-20261203T101900Z-popen-breaks-the-windows-build
occurrences: 1
severity: Medium
tags: [tech:github-actions, phase:planning, kind:verification-gap]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T21:40:00Z
---
## Trigger
Amending a CI command that runs in a matrix with a Windows (Git Bash) job.
## What went wrong
To fix a PATH problem the planner wrote `PD_CLI="$(command -v dotnet) ..."`, which on Windows yields `/c/Program Files/dotnet/dotnet`, broken by the test's non-POSIX split; cold-read pass 2 found it. The same pass found the JUnit-to-test-id rule undefined for ranged test names.
## Correction
PD_CLI is plain `dotnet ...` (the tests resolve the executable themselves); the id-expansion rule is written in PLAN.md conventions.
## Prevention rule
For every command added to a step that runs on more than one runner, write down its result on each runner (path forms, quoting, exit codes) before committing the amendment.
## Detection check
Each amended CI command in research/coldread/pass-N.md has a per-runner note.
## Evidence
research/coldread/pass-2.md
