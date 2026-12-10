---
id: L-20261210T194600Z-engine-scope-read-from-one-file
title: The exported engine's scope was concluded from one file; R5 showed live pots need code outside the step lambda
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: High
tags: [domain:audio, tech:csharp, tech:cpp, phase:research, kind:wrong-assumption]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T19:46:00Z
---
## Trigger
Planning a port or code generator from an existing engine, after reading the file that builds its main per-sample function.
## What went wrong
The planner read CompiledCircuit.cs and wrote that translating the step lambda gives the engine (C-005, first D-003). The R5 reviewer found that live controls also need LinearPortReduction.Update, a second compiled lambda (the Jacobian evaluator), SolveLinearStep, the step driver, the oversampler, the DC state and the control layer.
## Correction
D-003 was rewritten to list every piece, C-005 was restated and its knowledge item superseded.
## Prevention rule
Before deciding what a port must contain, trace every call and every array the main function reads back to the code that writes it at run time, and list each writer in the decision.
## Detection check
The decision that scopes a port names, for every live array the generated code reads, the routine that updates it.
## Evidence
research/rounds/r5-adversarial-report.md, section C-005; plan/DECISIONS.md D-003.
