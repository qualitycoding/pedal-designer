---
id: L-20261211T120100Z-upstream-ci-scope-assumed
title: The plan assumed upstream builds and threading facts that upstream's own files contradict
status: active
supersedes: []
recurrence_of: L-20261211T091500Z-preview-defaults-not-read
occurrences: 2
severity: High
tags: [tech:dotnet, tech:vst3, tech:iplug2, phase:research, kind:wrong-assumption]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T12:01:00Z
---
## Trigger
Writing a CI or plug-in step that relies on what an upstream project does (which projects build on Linux, which script fetches a dependency, which thread calls a callback) without citing the upstream file.
## What went wrong
D-004 fetched the VST3 SDK through iPlug2's download-vst3-sdk.sh, which deletes `.git*` and defeats the commit check; S-002 built the whole SpiceForge solution on Linux, which upstream builds only on Windows; D-003 said there was no main-thread engine work although iPlug2 calls OnReset from setupProcessing and setProcessing.
## Correction
SDK by plain git clone; Linux builds only SpiceForgeServer and Validate; D-003 threading contract and `PdDsp::reset`.
## Prevention rule
For every step that depends on upstream behaviour, cite the upstream file and line at the pinned commit in the step or its decision.
## Detection check
Each such statement in DECISIONS.md or PLAN.md has a file:line citation at a pinned SHA.
## Evidence
Audit pass 4 P4-01 (APPDATA redirect on Windows; K-20261211T140000Z). research/audit/pass-1.md AA-17, AA-19, AA-22; knowledge items K-20261211T120200Z, K-20261211T120201Z, K-20261211T120202Z.
