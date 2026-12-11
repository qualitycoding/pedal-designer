# Pre-mortem round 2 (T2, fresh context, opus), 2026-12-11

Reviewer read the branch at 86f4573, upstream SpiceForge SettingsStore.cs 65-79, Simulating/Simulation.cs 295-320, SchematicProcessor.cs, SpiceForgeRenderer Program.cs 112-194, CircuitBenchmarks.md, LessonsLearned.md, LiveSPICE Tests/Unstable, and the skill's make_blind_pairs.py; it built a numeric model of T-070's margin (outside the repository).

## Incident reports (summarised)
- INC-A (Critical): the plug-in did not sound like the editor because the editor ran 4x/sinc/cap 32 while every test compared the 8x/linear/cap 8 configuration (PM2-01).
- INC-B (Critical): tests_extra failures and stale or coarse accepted-red entries let CI go green with red tests (PM2-02, PM2-03, PM2-07).
- INC-C (Critical): a rate defect shared by both engines passed T-029; config.h kept the template's unique ID while the manifest looked right; the plug-in's host-value path was never tested (PM2-04, PM2-05, PM2-06).
- INC-D (High): the amended T-070 failed for a correct engine; T-032 Fuzz Face cases had no gate route; T-025 conflicted with the vcvars import (PM2-08, PM2-09, PM2-11).

## Findings and dispositions
| PM | Severity | Likelihood | Class | Disposition |
|---|---|---|---|---|
| PM2-01 | Critical | expected | new | R-033: S-003 action 6a sets preview defaults; export.engineSettings; T-053 and T-020 assertions; G-LISTEN Q7 |
| PM2-02 | Critical | plausible | residual vs R-014, R-017 | R-034: D-016 node-id allow-list fails on untagged failures; S-010 and S-ADVERSARIAL Done-whens name tests_extra node ids |
| PM2-03 | Critical | plausible | residual vs R-017 | R-035: D-016 owner-step expiry, gate-record check, node ids; S-INTEGRATE only gate entries |
| PM2-04 | Critical | plausible | residual vs R-005 | R-036: T-029 adds rc2 ngspice references at 44.1 and 96 kHz for both engines; oracle meets them (-115.3, -128.7 dB) |
| PM2-05 | Critical | plausible | residual vs R-008, R-014, R-022 | R-037: D-003 pd_plugin_dsp.hpp shared by plug-in and harness; tests_extra normalised-switch test; FP-flag check |
| PM2-06 | Critical | plausible | residual vs R-009 | R-038: D-008 exact ID formula; T-033 recomputes it and checks config.h |
| PM2-07 | Critical | remote | residual vs R-011 | R-039: D-016 two invocations, env unset, scope count by classname |
| PM2-08 | High | expected | new | R-040: T-070 criterion: -110 dB and 6 dB margin, skip below -115 dB stem gap; SP04c passes at -80 to -117 dB and fails inverted |
| PM2-09 | High | plausible | new | R-041: G-005 triggers extended; T-032 uses ts9_log instead of the Fuzz Face |
| PM2-10 | High | plausible | new | R-042: D-003 two-slot snapshot with atomic publish; stale line removed; TSan tests_extra test |
| PM2-11 | High | plausible | new | R-043: T-025 hides ProgramFiles; D-008 vswhere path from %ProgramFiles(x86)% |
| PM2-12 | Medium | plausible | residual vs R-013 | R-044: tests_extra test with vcvars stripped |
| PM2-13 | Medium | expected | new | R-045: collector-current criterion; fuzz_face added to T-012 |
| PM2-14 | Medium | plausible | new | R-046: bench moved out of emit; job durations recorded |
| PM2-15 | Medium | plausible | new | R-047: OVER_BUDGET at 96 kHz |
| PM2-16 | Medium | expected | new | R-048: harness --report-capped |
| PM2-17 | Medium | plausible | new | R-049: PD_CACHE_DIR |
| PM2-18 | Medium | expected | new | R-050: bundle name carries the 4-character code |
| PM2-19 | Low | remote | new | R-051: persist-credentials: false |
| PM2-20 | Low | plausible | new | R-052: tests_extra test; T-029 parity includes 88.2 kHz |

Reviewer's count: new-or-residual Critical = 7, new-or-residual expected/plausible High = 4. All mitigated before round 3; frozen amendments re-frozen at 99 testcases (47 ids); SP04c checks the amended T-070 at four gaps; the oracle meets the new 44.1 and 96 kHz references.
