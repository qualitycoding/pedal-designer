# Pre-mortem round 3 (T2, fresh context, opus), 2026-12-11

Reviewer read the branch at b11644f, upstream iPlug2 (.gitignore, Dependencies/IPlug, VST3.cmake, IPlug_include_in_plug_src.h 101-107), SpiceForge (SpiceForgeRenderer, SchematicProcessor, CircuitLoader, LinearPortReduction, SettingsStore, SimulationService, simulation.ts) and CPython 3.12 _winapi.c; it checked two suspicions and dropped them (T-025 on Windows holds; JUnit classnames start with `tests.`). External sources it cited for PM3-01: Launchpad bug 2056762; llvm-commits June 2025 (ASLR bits 28 for sanitizer builds); google/sanitizers issue 856.

## Incident reports (summarised)
- INC-1 (Critical): stereo tracks drove pedals 6 dB hotter; an accepted-red entry hid a later -20 dB regression and a cross-runner one.
- INC-2 (Critical): audio-thread tests in tests_extra never ran (TSan start-up failure skipped; platform-only skips; no skip check).
- INC-3 (High): cache verification could never pass, so exports re-fetched every time and failed offline.
- INC-4 (High): settle after rate change had no trigger; preview settings changed per simulation bypassed the defaults fix.

## Findings and dispositions
| PM | Severity | Likelihood | Class | Disposition |
|---|---|---|---|---|
| PM3-01 | Critical | plausible | residual vs R-034, R-037, R-042 | R-053: D-016 Required tests_extra (required list per runner, skip = failure, extra annotations, setarch -R); S-010/S-ADVERSARIAL Done-whens |
| PM3-02 | Critical | plausible | residual vs R-035, R-017 | R-054: D-016 gate entries carry os and accepted figure with tolerance |
| PM3-03 | Critical | plausible | residual vs R-021 | R-055: 0.5 x (L + R) in D-003/D-008; --stereo-dup test in tests_extra |
| PM3-04 | High | expected | new | R-056: D-008 verification excludes the SDK folder from iPlug2 status; second-run-fetches-nothing test |
| PM3-05 | High | plausible | new | R-057: D-003 rate-indexed snapshots, OnIdle service of settle requests; ASan rate-change test |
| PM3-06 | High | plausible | residual vs R-033 | R-058: export.emit and engineSettings read the running simulation; dialog confirmation; UI fallbacks changed |
| PM3-07 | Medium | plausible | new | R-059: both invocations then one checker call with both files |
| PM3-08 | Medium | plausible | new | R-060: single literal writer; Bass & Mid+'s fixture test |
| PM3-09 | Medium | plausible | residual vs R-047 | R-061: warn on 48 kHz budget; skip while playing |
| PM3-10 | Medium | plausible | residual vs R-013, R-044 | R-062: detect after vcvars import; pkg-config module probe |
| PM3-11 | Medium | plausible | residual vs R-018 | R-063: OS lock; kill-during-fetch test |
| PM3-12 | Medium | remote | residual vs R-042 | R-064: adopted counter; private recovery copy; 1,000-restore TSan test |
| PM3-13 | Low | expected | new | R-065: D-004/S-010 bundle names; S-002 outputs; Interfaces DC note |
| PM3-S1 | Critical if real | speculative | new | R-066: literal writer only; no schematic text in comments; newline name refused |

Reviewer's count: new-or-residual Critical = 3, expected/plausible High = 3 (PM3-S1 speculative, not counted). All mitigated by decision and plan edits (no frozen-test change in this round). Frozen-test validity: every frozen test judged able to pass and fail except T-053 (preview settings), now backed by the dialog check and S-012's UI work; T-053's frozen assertions stay valid.
