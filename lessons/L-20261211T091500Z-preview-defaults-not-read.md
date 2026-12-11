---
id: L-20261211T091500Z-preview-defaults-not-read
title: The plan asserted the editor preview used the export's engine settings without reading the server's defaults
status: active
supersedes: []
recurrence_of: L-20261210T194600Z-engine-scope-read-from-one-file
occurrences: 1
severity: Critical
tags: [domain:audio, tech:csharp, phase:research, kind:wrong-assumption]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T09:15:00Z
---
## Trigger
Stating that two entry points of an upstream application share a configuration, after reading one of them.
## What went wrong
D-003 said `pd render`, `pd bench` and the editor preview all use linear/8x/cap 8 (C-031); the server's SettingsStore and Simulation defaults are 4x/sinc/cap 32, so the editor would not sound like the exported plug-in. Pre-mortem round 2 found it; round 1 had also missed mitigation residuals (tests_extra invisible, config.h unchecked).
## Correction
S-003 changes the server defaults; `export.engineSettings` and T-053 check that preview and export agree.
## Prevention rule
For every "X uses the same settings as Y" statement, cite the file and line where each of X and Y reads its settings, at the pinned commit.
## Detection check
Each such statement in DECISIONS.md carries two file:line citations.
## Evidence
premortem/round-2.md PM2-01.
