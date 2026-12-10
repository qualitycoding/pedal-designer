---
id: L-20261210T194700Z-control-matching-rules-not-traced
title: Block control naming was decided without reading every place that matches control names
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Medium
tags: [domain:audio, tech:csharp, phase:research, kind:wrong-assumption]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T19:47:00Z
---
## Trigger
Designing how a new feature (here reusable blocks) names things that an existing system already looks up by name.
## What went wrong
The planner read CircuitLoader's matching and proposed qualified names, but missed DynamicPots' own prefix and its fallback to bare names and groups, and that groups gang across instances; R5 found both.
## Correction
D-006 now names controls by instance path everywhere, matches only on the full name and qualifies groups per instance; C-007 restated, C-028 added.
## Prevention rule
Before changing how a name is formed, grep for every comparison against that name (equality, prefix, group, case-insensitive) and list each site in the decision.
## Detection check
`grep -rn "nameOrGroup\|Matches(\|\.Group" ` over the upstream source has every hit listed in docs/UPSTREAM_CHANGES.md or the decision.
## Evidence
research/rounds/r5-adversarial-report.md, section C-007.
