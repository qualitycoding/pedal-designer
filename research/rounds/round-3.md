# Research round 3 (2026-12-10)

Steps: R3 gap analysis over claims.json; R4 depth on the load-bearing claims still single-source (C-016, C-017, C-019, C-020).

## Results
- C-017 corroborated by LiveSPICE's own Simulation.cs (different author from SpiceForge), which interpolates the input linearly over the oversampled steps and divides the summed output by the factor.
- C-019 corroborated by SpiceForge's LessonsLearned.md line 494 alongside the renderer's code.
- C-020 corroborated by SpiceForgeServer/Documents/CircuitChecker.cs lines 69-90.
- C-016 stays single-source: the topology of the two fixture schematics was traced by hand from the files (the R5 reviewer re-traced it and agreed, but from the same files). It cannot be verified in the planning sandbox (no LiveSPICE build, D-009). Logged as a risk for Phase 4; the first CI run of T-010/T-011 verifies it.

## Saturation
This round produced no new load-bearing claim, no confidence downgrade and no unresolved contradiction (the one contradiction, iPlug2's licence in the owner's document, is resolved by C-010). With the minimum of 3 rounds met, research stops here and R7 runs.

## Sources checked
| # | Source | URL | Accessed | Outcome | Reason | Licence (read where) |
|---|---|---|---|---|---|---|
| 1 | LiveSPICE Circuit/Simulation/Simulation.cs @b4403c1 | https://github.com/mikeoliphant/LiveSPICE/blob/b4403c107a989813409424651eddfd400472f953/Circuit/Simulation/Simulation.cs | 2026-12-10 | corroborating | C-017 | MIT (LICENSE) |
| 2 | SpiceForge DesignDocs/LessonsLearned.md line 494 @73b0f3f | https://github.com/mikeoliphant/SpiceForge/blob/73b0f3f04f512b176db4f7f6ab7d9587c00e26bd/DesignDocs/LessonsLearned.md | 2026-12-10 | corroborating | C-019 | MIT (LICENSE) |
| 3 | SpiceForge SpiceForgeServer/Documents/CircuitChecker.cs @73b0f3f | https://github.com/mikeoliphant/SpiceForge/blob/73b0f3f04f512b176db4f7f6ab7d9587c00e26bd/SpiceForgeServer/Documents/CircuitChecker.cs | 2026-12-10 | corroborating | C-020 | MIT (LICENSE) |
