# Assumption audit 4.7, pass 3 (final; T2, fresh context, opus), 2026-12-11

Pass-2 fixes were confirmed except for the five below (unsupported = 2, contradicted = 3). All five are amended in the plan. Pass 3 is the last pass allowed (bound 3), so these amendments have not been reviewed again. They are listed as residual in the final report.

| Item | Disposition |
|---|---|
| C1 AA-25 test could not fail | runs without PD_SETTINGS_DIR; temporary HOME/XDG/APPDATA hold the upstream file |
| C2 `recoveries` undefined; NaN test | harness prints recoveries and exits 6; bench reports it; NaN test expects exit 6 |
| C3 proceed-without-build had no branch | Done-when and Branches updated |
| U1 OnReset not callable from bench | `PdDsp::reset(rate)` named; test calls it |
| U2 Validate baseline step missing | ci.yml step 12a, scripts/validate_baseline.sh |
