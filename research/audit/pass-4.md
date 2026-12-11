# Assumption audit 4.7, pass 4 (T2, fresh context, opus), 2026-12-11

Granted by the owner (override-round-limit). Pass-3 fixes C2, C3 and U2 confirmed against the frozen tests; the six findings below (unsupported = 4, contradicted = 2) are amended.

| Item | Class | Disposition |
|---|---|---|
| P4-01 C1 on Windows | contradicted | S-003 6a: Linux only, skip-ok on windows-2022; K-20261211T140000Z |
| P4-02 engine selection without fade | unsupported | D-003 Reset entry points (constructor and reset never fade) |
| P4-03 two stderr objects; stray backtick | unsupported | one summary object; backtick removed |
| P4-04 baseline route | unsupported | notices from validate_baseline.sh; log uploaded; script in S-002 Outputs |
| P4-05 audit links | contradicted | ASSUMPTION_AUDIT rows cite real locations |
| P4-06 pass-2 classes | unsupported | Class column added to pass-2.md from the auditor's report |
