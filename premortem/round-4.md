# Pre-mortem round 4 (T2, fresh context, opus), 2026-12-11

Reviewer read the branch at 25ef83d and upstream SpiceForge (CompiledCircuit.cs 11-75, 345-396, 488-498, 625-635; SettingsStore.cs; ServerOptions.cs 24; SimulationService.cs; simulation.ts) and iPlug2 (IPlugVST3.cpp 20-95; IPlugVST3_Timer.h; IPlugVST3_View.h 478-483; IPlugAPIBase.cpp; IPlugParameter.cpp 80-150; IPlugParameter.h 524-526; IPlugConstants.h 89-111); it checked FORTIFY's abort on a 40-byte strcpy into char[32] and -Wtrigraphs with g++ 13.3.

## Incident reports (summarised)
- INC-1 (Critical): two instances shared mutable engine arrays; long nested control names overflowed iPlug2's 32-byte parameter name.
- INC-2 (Critical): accepted-red tolerance compared the wrong figure; xUnit ran no tests and exited 0; an unlisted skipped tests_extra test hid a review fix.
- INC-3 (High): the settle protocol deadlocked on a rate change and needed OnIdle that Linux hosts may not run; preview-settings text contradicted frozen T-053; capping unmeasured.

## Findings and dispositions
| PM | Severity | Likelihood | Class | Disposition |
|---|---|---|---|---|
| PM4-01 | Critical | plausible | new | R-067: D-003 per-instance mutable arrays; two-instance TSan test |
| PM4-02 | Critical | plausible | new | R-068: D-003 display-name truncation with hash suffix; long-name export and pluginval test |
| PM4-03 | Critical | plausible | residual vs R-054 | R-069: D-016 same assertion, every figure, figure-less never accepted; three failing cases shown |
| PM4-04 | Critical | plausible | new | R-070: D-016 xUnit TRX check with TreatNoTestsAsError and required_xunit.txt |
| PM4-05 | Critical | plausible | residual vs R-053 | R-071: D-016 skip-ok rule; any other skip fails |
| PM4-06 | High | plausible | residual vs R-057, R-064 | R-072: D-017 no settling in the plug-in |
| PM4-07 | High | plausible | new | R-073: Interfaces rows with optional sim; own settings folder; stored-options clause removed |
| PM4-08 | High | plausible | residual vs R-041, R-033 | R-074: NEWTON_CAPPED pre-flight warning with test; METRICS capped fraction |
| PM4-09 | Medium | plausible | residual vs R-057 | R-075: D-017 |
| PM4-10 | Medium | plausible | residual vs R-063 | R-076: S-010 kill test; implementer adds stale-tmp cleanup under the lock (named here as the expected fix) |
| PM4-11 | Medium | expected | new | R-077: S-010 action 1 rewritten |
| PM4-12 | Low | remote | new | R-078: literal writer escapes every ? |
| PM4-13 | Low | plausible | new | R-079: MSVC version logged |
| PM4-14 | Low | plausible | new | R-080: README note (S-013) |

Reviewer's count: new-or-residual Critical = 5, expected/plausible High = 3. All mitigated before round 5; the snapshot machinery was removed (D-017) rather than patched a fourth time. Round-3 amendments found sound: setarch -R wrapping, rc handling, classname scope check, cache exclusion pathspec.
