# Pre-mortem round 6 (T2, fresh context, opus), 2026-12-11

Granted by the owner (GATE-PREMORTEM-r1: `override-round-limit: another round please`). Review base 2407d4e, head c5e2228; focus on the round-5 mitigations, D-018 and the assumption-audit fixes.

## Incident reports (summarised)
- INC-1: reset fix shipped broken; its test compared two instances that both went through reset, so it could not fail.
- INC-2: harness used the new reset entry point, which started the fade; parity tests failed and the emitter was blamed.
- INC-3: the blocking Validate step failed on cases already failing at 73b0f3f, so CI never went green and S-INTEGRATE halted.

## Findings and dispositions
| PM | Severity | Likelihood | Class | Register | Disposition |
|---|---|---|---|---|---|
| PM6-01 | Critical | plausible | residual vs R-081, R-113 | R-130 | debugState assertion; compare with a constructed instance; shown failing |
| PM6-02 | High | plausible | residual vs R-085 | R-131 | constructor and reset never fade; callers call startFade |
| PM6-03 | High | plausible | new | R-132 | ci/validate_baseline.txt; validate_check.sh fails only on new cases; after pytest |
| PM6-04 | High | plausible | new | R-133 | no sweep in pre-flight bench; G-005 trigger; rule excludes BENCH_FAILED |
| PM6-05 | Medium | plausible | residual vs R-093 | R-134 | hash of the whole emitted project |
| PM6-06 | Medium | plausible | residual vs R-084 | R-135 | per-circuit inventory, write counters |
| PM6-07 | Medium | plausible | residual vs R-093, R-110 | R-136 | commit on top, no force; SHA links |
| PM6-08 | Low | plausible | residual vs R-087 | R-137 | kill on exit/cancel; build lock file |
| PM6-09 | Low | plausible | residual vs R-103 | R-138 | Linux only with skip-ok on Windows |

Reviewer's count: new-or-residual Critical = 1, expected/plausible High = 3. All nine are amended in the plan (see Register column); the amendments are unreviewed (R-098).
