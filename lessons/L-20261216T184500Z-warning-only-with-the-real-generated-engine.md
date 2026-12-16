---
id: L-20261216T184500Z-warning-only-with-the-real-generated-engine
title: A warning-free compile against a hand-written stand-in engine does not show that the harness compiles warning-free against the generated one
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Low
tags: [tech:cpp, tech:gcc, phase:implementation, kind:warnings]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-16T18:45:00Z
---
## Trigger
The first CI run with the real emitted engine failed T-021, T-022, T-023 and T-029 on Ubuntu only: g++ 13 at -O2 with -Wall -Wextra -Werror reported `id` (and `value`) in the harness as possibly uninitialised.
## What went wrong
Before pushing I had compiled the harness with g++ 13.3 against a stand-in Engine.hpp/Engine.cpp, which compiled cleanly. Whether -Wmaybe-uninitialized fires depends on what the optimiser inlines, and the real engine changes that. MSVC at /W4 did not report it, so Windows passed.
## Correction
Both locals are initialised at their declaration (`int id = 0; double value = 0.0;`).
## Prevention rule
In the harness and the runtime, initialise every local that a helper fills through a pointer. A local compile against a stand-in is a smoke test, not the warning check: the warning check is the compile of the emitted engine.
## Detection check
`grep -n "^ *int id;\|^ *double value;" PedalDesigner.Export/Template/harness/pd_engine_render.cpp` prints nothing.
## Evidence
CI at ed04e1b (ubuntu job 153610796800: fail-detail 1 to 8 with `'id' was declared here`); CI at ba0a5e4 passed T-021, T-022, T-023, T-029 on both runners.
