# Pre-mortem round 1 (T2, fresh context, opus), 2026-12-10/11

Reviewer read the generation branch at cfd8fa5 and upstream files at the pinned commits (SpiceForge SchematicProcessor.cs 177-190, 252; LinearPortReduction.cs 55-430; CompiledCircuit.cs 72-75, 264; build.yml; iPlug2 download-vst3-sdk.sh 1-43; IPlugVST3_ProcessorBase.cpp 215-241; Documentation/cmake.md).

## Incident reports (summarised)
- INC-1 (Critical): exported pedals mis-voiced at 44.1 and 96 kHz; switch and log taper wrong in the plug-in; re-export under the same name re-mapped saved automation. Every check green because tests ran only at 48 kHz, pots only at 0 and 1, no switch fixture, ID from the name only. (PM-01, PM-04, PM-05, PM-18)
- INC-2 (Critical): exporter translated the preview's circuit through the static lambda; a block capture overwrote an earlier block. (PM-03, PM-06)
- INC-3 (Critical via verification gap): S-004's SDK check impossible and then weakened; real-time tests flaked into permanent red; a later parity regression went unseen; export failed on a desktop with VS 2026; partial cache never repaired; T-070 void; frozen scope bypassable. (PM-02, PM-07, PM-08, PM-09, PM-11, PM-13, PM-14, PM-16)

## Findings
| PM | Severity | Likelihood | Class | Disposition |
|---|---|---|---|---|
| PM-01 | Critical | expected | new | R-005: D-003 per-rate engines, unsupported-rate pass-through; T-029 (1 test) |
| PM-02 | Critical | expected (void check) | residual vs L-20261106T010000Z | R-006: T-070 amended (fit-residual 20 dB rule); SP04b shows pass and fail (0 new tests) |
| PM-03 | Critical | plausible (concurrent preview build) | new | R-007: D-003 instance StepLambda; xUnit concurrency test (1 non-frozen test) |
| PM-04 | Critical | plausible | residual vs L-20261007T150600Z | R-008: T-032 with sp3t, blues_breaker, fuzz_face mid-travel, ramp (1 test, 2 fixtures) |
| PM-05 | Critical | plausible | new | R-009: D-008 ID from name + layout; T-033 (1 test) |
| PM-06 | Critical | plausible | new | R-010: D-006 name rule and --overwrite; T-045 (1 test) |
| PM-07 | Critical | remote | new | R-011: D-016 scope check script in CI (1 step) |
| PM-08 | High | expected | new | R-012: S-004 clones and verifies the SDK itself (script text) |
| PM-09 | High | expected | residual vs L-20261009T092005Z, L-20261203T101900Z | R-013: D-008 toolchain detection via vswhere, git calls in pd; xUnit generator test |
| PM-10 | High | plausible | residual vs L-20261009T161100Z, L-20261101T140000Z | R-014: D-003 plug-in audio path; 3 tests_extra tests (S-010 2a) |
| PM-11 | High | expected | new | R-015: T-030/T-031 amended to 0.1 % over half after 1 s warm-up; run_attempt logged (D-016) |
| PM-12 | High | expected | new | R-016: D-007 property classes; T-044 adds pf_bad_diode |
| PM-13 | High | plausible | new | R-017: D-016 accepted-red allow-list script |
| PM-14 | High | plausible | new | R-018: D-008 atomic verified cache with lock; tests_extra test |
| PM-15 | High | plausible | new | R-019: D-008 OVER_BUDGET warning; informational Big Muff bench; README limit |
| PM-16 | Medium | plausible | new | R-020: D-016 runner retirement rule (owner-approved amendment) |
| PM-17 | Medium | expected | new | R-021: D-008 target name, base-62 4CC, PLUG_CHANNEL_IO |
| PM-18 | Medium | expected | residual vs L-20261106T180100Z | R-022: G-LISTEN question 6 (DAW at 44.1 and 48 kHz) |
| PM-19 | Medium | remote | new | R-023: listen-evidence split into read-only build and write-only publish jobs |
| PM-20 | Medium | remote | new | R-024: D-008 session registry with engine hash |
| PM-21 | Medium | plausible | new | R-025: S-INTEGRATE fix-commit wording, link rewrite; report states merge needed |
| PM-22 | Medium | expected over time | new | R-026: T-022/T-029/T-032 guard parity; docs/UPSTREAM_CHANGES.md lists ported ranges |
| PM-23 | Medium | expected | new | R-027: D-008 asynchronous export.build with progress |
| PM-24 | Medium | present | new | R-028: PRIOR_KNOWLEDGE.md rule restored |
| PM-25 | Medium | remote | residual vs R-004 | R-029: S-003 On failure widened |
| PM-26 | Low | expected | new | R-030: scripts/write_baseline.py; HANDOFF count corrected |
| PM-28 | Low | remote | new | R-031: ENVIRONMENT.md lists the packages now |
| PM-27 | Medium | speculative | new | R-032: T-030 measures the live engine; S-REVIEW checks allocation in Set paths |

Counts: 7 new or residual Critical, 8 High, 11 Medium (one speculative), 2 Low. Lens coverage: all lenses examined (technical, dependency drift, research assumptions, implementer misinterpretation, integrity, past lessons with all 116 checklist rules, untrusted content, integration, scale and performance, security, operations, CI platform coverage, audio thread). The reviewer's section on single-source claims found C-032's inference false (PM-08) and C-005's thread-safety caveat dropped (PM-03); the rest held.

## Resolution
All Critical and expected/plausible High findings were mitigated in the plan before round 2: decision changes D-003, D-004, D-006, D-007, D-008, D-016; frozen-test amendments (T-029, T-032, T-033, T-045 added; T-030, T-031, T-044, T-070 changed) re-frozen at 95 testcases; SP04b shows the amended T-070 failing with an inverted key on a -80 dB bundle.
