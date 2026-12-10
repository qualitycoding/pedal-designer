---
id: K-20261210T194500Z-spiceforge-s-compiled-step-is-one-system-linq-expr
statement: "SpiceForge's compiled step is one System.Linq.Expressions lambda (reachable through the internal static CompiledCircuit.LastStepForTesting) using only arithmetic, branches, a goto-based loop, array access and calls to Math/StandardMath, plus CircuitInterpreter.SolveLinearStep above 8 Newton unknowns, so it is mechanically translatable to C++; it is not the whole engine: live controls also need LinearPortReduction.Update and a second compiled lambda (the linear-term Jacobian evaluator), and a plug-in also needs the step driver, the oversampler, the DC initial state and SchematicProcessor's taper, ramp and ganging logic."
status: current
supersedes: [K-20261210T183004Z-spiceforge-s-compiled-engine-builds-one-system-lin]
tags: [subject:spiceforge, domain:audio, tech:csharp, phase:research]
applies_to_version: "73b0f3f04f512b176db4f7f6ab7d9587c00e26bd"
source: { url: "https://github.com/mikeoliphant/SpiceForge/blob/73b0f3f04f512b176db4f7f6ab7d9587c00e26bd/SpiceForge/CompiledCircuit.cs", doi: "", title: "CompiledCircuit.cs", locator: "lines 11-75, 240-266", accessed: "2026-12-10", tier: 1 }
confidence: corroborated
derived_from: [C-005]
discovered_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T19:45:00Z
---
Generated from C-005 in research/claims.json (round 2). Supersedes the round-1 item, whose statement was incomplete or wrong.
