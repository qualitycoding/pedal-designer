---
id: L-20261210T182000Z-third-party-build-refused
title: A dotnet build of a cloned third-party repository was refused by the session's permission classifier
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Medium
tags: [tech:agent-tools, phase:research, kind:environment]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T18:20:00Z
---
## Trigger
A planning spike needs to compile and run a cloned upstream project (here SpiceForge with `dotnet build`) inside the cloud planning sandbox, where the session runs in auto mode with a permission classifier.
## What went wrong
The planner ran a combined command that initialised nested submodules and ran `dotnet build` on the clone. The classifier refused the whole command, and the spike could not run.
## Correction
The planner moved every spike that executes upstream code to CI on the target repository (D-009). It kept local spikes to its own code and to system tools installed from the distribution archive (ngspice).
## Prevention rule
Before planning a local spike that builds or runs a cloned third-party project, record in the round log that it may be refused, and give the same spike a CI route in the plan from the start.
## Detection check
`grep -n "CI route" research/rounds/round-*.md` shows a CI route beside every spike that runs third-party code.
## Evidence
research/rounds/round-1.md, Environment probes.
