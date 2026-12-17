---
id: L-20261217T010000Z-references-and-engine-must-start-from-the-same-state
title: Phrases that began with a non-zero first sample made the rc2 candidate differ from its ngspice reference by -27 to -52 dB
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: High
tags: [tech:ngspice, phase:verification, kind:premise]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-17T01:00:00Z
---
## Trigger
Second evidence build (run 49939949259): the clipper stems matched their references at -99.6 to -115.6 dB, but every rc2 stem was at -27.2 to -51.6 dB, failing the frozen -80 dB limit (the G-005 check of S-LISTEN action 3).
## What went wrong
ngspice starts a transient at the DC operating point of the source's first value, so a capacitor is charged to the first sample; the exported engine starts at its export-time state with input 0. The frozen accuracy input starts at 0, so T-010/T-011 never showed it; my Karplus-Strong phrases began at up to 0.5. The clipper has no memory, so only rc2 showed it. A closed-form estimate of the decaying transient (state-space of the two RC stages, first sample 0.41) gave -35.6 dB for the arpeggio phrase against -32.5 dB measured.
## Correction
make_di.py fades every phrase in from exact silence over 5 ms.
## Prevention rule
A comparison of two simulators on a circuit with memory needs the same initial state on both sides: start the input at 0 (or set the initial conditions explicitly), and estimate the size of a suspected cause from the circuit before spending a long run on a fix.
## Detection check
`python -c "import numpy as np; print(np.fromfile('build/listen/di/lead.f64','<f8')[0])"` prints 0.0; METRICS.md lists every stem within -80 dB.
## Evidence
EXECUTION_LOG.md S-LISTEN rows; run 49939949259.
