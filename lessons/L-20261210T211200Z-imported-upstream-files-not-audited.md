---
id: L-20261210T211200Z-imported-upstream-files-not-audited
title: Files imported with a fork (upstream workflows) were not checked against the plan's own frozen checks
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: High
tags: [tech:github-actions, tech:git, phase:planning, kind:scope]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T21:12:00Z
---
## Trigger
A plan step merges an upstream repository wholesale while frozen tests scan the whole repository (here every workflow file).
## What went wrong
SpiceForge's build.yml (moving -latest labels) and release.yml (publishes releases) would have arrived with the merge and failed T-080/T-082 or published without G-002.
## Correction
S-001 removes upstream workflows and lists them in docs/UPSTREAM_CHANGES.md and DEVIATIONS.md.
## Prevention rule
Before planning an import, list every upstream file that a frozen test, CI trigger or publishing path would touch and decide each one in the step.
## Detection check
The import step names every upstream .github file and its fate.
## Evidence
Cold-read pass 1 report, recorded in research/coldread/pass-1.md.
