---
id: L-20261211T082500Z-plugin-host-contract-not-specified
title: The exported plug-in's host contract (sample rate, IDs, switch values, audio-thread behaviour) was left to the implementer
status: active
supersedes: []
recurrence_of: L-20261007T150800Z-host-facing-accessors-missing
occurrences: 2
severity: Critical
tags: [domain:audio, tech:vst3, tech:cpp, phase:planning, kind:scope]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T08:25:00Z
---
## Trigger
Planning a generator of audio plug-ins whose engine was designed for one fixed rate inside another application.
## What went wrong
The plan fixed the engine at 48 kHz without saying what the plug-in does at other host rates, derived plug-in IDs from the name only, tested controls only at their end positions, and stated real-time rules only as prose. Pre-mortem round 1 traced silently wrong audio and re-mapped sessions through every Done-when.
## Correction
D-003 (per-rate engines, audio-path rules), D-008 (ID from name and layout, channels, codes) and frozen tests T-029, T-032, T-033 were added before implementation.
## Prevention rule
For any exported plug-in, write the host contract as a decision before designing tests: supported sample rates and behaviour outside them, IDs and their stability across re-exports, parameter value meanings and name length limits, channel layout and gain, per-instance versus shared state, which thread runs any non-audio work, and what the audio callback may lock, allocate or wait on; give each item a test. Prefer designs with no cross-thread engine work at all.
## Detection check
DECISIONS.md has one line for each of the five contract items and TRACEABILITY.md names a test for each.
## Evidence
premortem/round-1.md (PM-01, PM-04, PM-05, PM-10); recurrence in premortem/round-4.md (PM4-01, PM4-02, PM4-06, PM4-09), resolved by D-017.
