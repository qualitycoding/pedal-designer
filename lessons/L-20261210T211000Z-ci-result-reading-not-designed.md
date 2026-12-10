---
id: L-20261210T211000Z-ci-result-reading-not-designed
title: The plan said to read CI results from artifacts and logs that need a token the implementer may not have
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: High
tags: [tech:github-actions, phase:planning, kind:verification-gap]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T21:10:00Z
---
## Trigger
A plan whose implementer verifies steps through CI on a public repository, with no token named.
## What went wrong
Done-when clauses read JUnit artifacts and job logs, which need authentication even for public repositories; the cold read found no credential and no unauthenticated route.
## Correction
D-016: the job writes passed and failed test ids as check-run annotations, readable without a token; polling bounds and allowed-red rules were added.
## Prevention rule
For every Done-when that reads CI output, name the exact endpoint and the credential it needs, and give an unauthenticated route when no credential is guaranteed.
## Detection check
grep -n 'CI green' plan/PLAN.md has a matching definition naming an endpoint in DECISIONS.md.
## Evidence
Cold-read pass 1 report, recorded in research/coldread/pass-1.md.
