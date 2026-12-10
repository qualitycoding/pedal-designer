---
id: L-20261210T185000Z-package-pins-typed-from-memory
title: Python package pins were written into ENVIRONMENT.md from memory before the registry lookup
status: active
supersedes: []
recurrence_of: L-20261004T102001Z-recalled-literature-facts-wrong
occurrences: 1
severity: Medium
tags: [tech:python, phase:planning, kind:process]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T18:50:00Z
---
## Trigger
Writing a requirements block (numpy, pytest, playwright) in plan/ENVIRONMENT.md while drafting, before the 1.3.6 lookup.
## What went wrong
The planner typed numpy 2.3.5, pytest 9.0.2 and playwright 1.57.0 from memory; the PyPI lookup the same hour showed 2.5.5, 9.2.0 and 1.65.3 as current.
## Correction
The lookup (research/spikes/sp03-pins/pins.out) was run and the pins replaced by the looked-up versions, which were installed to confirm they exist.
## Prevention rule
Run the registry lookup command first and paste versions from its output file; never type a version number into a plan file before the lookup output exists.
## Detection check
Every `==` pin in plan/ENVIRONMENT.md appears verbatim in a committed lookup output under research/spikes/.
## Evidence
research/spikes/sp03-pins/pins.out
