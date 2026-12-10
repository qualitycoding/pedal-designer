---
id: L-20261210T194800Z-thermal-temperature-arithmetic
title: The ngspice temperature matching LiveSPICE's VT was rounded by hand and then miscomputed
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Low
tags: [tech:spice, domain:audio, phase:research, kind:verification-gap]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T19:48:00Z
---
## Trigger
Converting a model constant (a thermal voltage) into a simulator option (a temperature).
## What went wrong
The planner used 21.02 degC from mental arithmetic, then wrote 21.0257 from a second mental estimate; the computed value with ngspice's constants is 21.0246 degC (R5 flagged the imprecision).
## Correction
The value was computed by a command and confirmed by a ngspice operating-point spike (SP06: implied VT 25.349997 mV).
## Prevention rule
Compute every derived constant with a committed command and confirm it with a probe in the target tool before writing it into a fixture or decision.
## Detection check
research/spikes/sp06-vt/vt.out exists and its implied VT matches the model constant to 1e-5 relative.
## Evidence
research/spikes/sp06-vt/vt.out.
