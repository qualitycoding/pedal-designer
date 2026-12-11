# Pre-mortem round 5 (T2, fresh context, opus), 2026-12-11: last permitted round (rigour standard)

Reviewer read the branch at 2407d4e and upstream SpiceForge and iPlug2 files (including IPlugVST3_ProcessorBase.cpp 210-245: OnReset is also called from setProcessing(false)).

## Incident reports (summarised)
- INC-1 (Critical): after a transport stop the plug-in played export-time control positions (reset reverted ParameterValues).
- INC-2 (Critical): preview-versus-export safeguards owned by no step; skip-ok runner-wide.
- INC-3 (High): fade-in against parity tests; Windows CI length; unrecoverable Windows cache.

## Findings and dispositions
| PM | Severity | Likelihood | Class | Disposition |
|---|---|---|---|---|
| PM5-01 | Critical | plausible | new | R-081: D-003 reset rule re-applies host values; tests_extra reset-matches-fresh test |
| PM5-02 | Critical | expected | residual vs R-071, R-053 | R-082: skip-ok per node id; S-REVIEW Done-when; zero-testcase check |
| PM5-03 | Critical | plausible | residual vs R-033, R-058, R-073 | R-083: S-003 6a and S-012 action 4 own them; two tests_extra tests |
| PM5-04 | Critical | plausible | residual vs R-067 | R-084: fuzz_face and blues_breaker; written-array coverage assertion |
| PM5-05 | High | expected | new | R-085: fade only via startFade and --fade |
| PM5-06 | High | plausible | new | R-086: bench input defined in Interfaces |
| PM5-07 | High | plausible | residual vs R-076, R-063 | R-087: read-only clearing, non-fatal leftovers, Job Object; kill test on both runners |
| PM5-08 | High | plausible | residual vs R-046 | R-088: timeout 240, polling 180, shared cache |
| PM5-09 | Medium | plausible | residual vs R-072 | R-089: README wording; G-LISTEN Q6 extremes |
| PM5-10 | Medium | plausible | new | R-090: atomic fade request |
| PM5-11 | Medium | expected | new | R-091: BENCH_SKIPPED; basis defined |
| PM5-12 | Medium | plausible | residual vs R-069 | R-092: absolute tolerance; informational keys ignored |
| PM5-13 | Medium | plausible | new | R-093: re-ask G-LISTEN Q2-Q5 on export changes |
| PM5-14 | Medium | plausible | new | R-094: settings read for comparison only; --oversample other than 8 refused |
| PM5-15 | Medium | plausible | new | R-095: CI script takes no lock |
| PM5-16 | Low | plausible | new | R-096: minimum size; rc2 build |
| PM5-17 | Low | expected | new | R-097: line edited |

Reviewer's count: new-or-residual Critical = 4, expected/plausible High = 4. The round-5 findings were mitigated by plan text, but no further independent round is permitted at rigour standard (maximum 5). Under protocol 4.5 the plan halts for the owner: GATE-PREMORTEM-r1.md asks whether to accept the residual risk that the round-5 mitigations are unreviewed, or to override the round limit.
