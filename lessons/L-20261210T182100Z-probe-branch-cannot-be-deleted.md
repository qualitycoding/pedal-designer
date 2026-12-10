---
id: L-20261210T182100Z-probe-branch-cannot-be-deleted
title: A permission-probe branch pushed to the target repository could not be deleted from the session
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Low
tags: [tech:git, phase:intake, kind:permissions]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T18:21:00Z
---
## Trigger
Phase 0.1 asks whether workflow files can be written, and the only way to find out is to push a branch that contains one.
## What went wrong
The planner pushed `probe/workflow-scope` expecting to delete it straight away. `git push --delete` failed twice through the session proxy ("remote end hung up"), so the branch stayed on the owner's repository.
## Correction
The planner left the branch in place and listed it in the Phase 5 report for the owner to delete.
## Prevention rule
Before pushing a probe ref, check that deleting refs works (delete a ref the run created with `git push --delete`); if it does not, push the probe content to the generation branch instead, as a commit that a later commit reverts.
## Detection check
`git ls-remote origin | grep -c probe/` prints 0 at the end of Phase 5, or the report lists every probe ref left behind.
## Evidence
research/rounds/round-1.md, Environment probes.
