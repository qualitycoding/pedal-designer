# Assumption audit 4.7, pass 1 (T2, fresh context, opus), 2026-12-11

Report received verbatim from the auditor (63 assumptions; unsupported = 17, contradicted = 10). Summary of dispositions:

| AA | Class | Disposition |
|---|---|---|
| AA-08 | unsupported | D-018 pluginval/editor fallback; S-004 a4 logs GL version |
| AA-11 | unsupported | ENVIRONMENT fallback is BLOCKED.md |
| AA-13 | unsupported | S-000 a4 real workflow-file push probe |
| AA-14 | unsupported | S-LISTEN a7 permissions and BLOCKED route |
| AA-17 | unsupported | Linux builds only SpiceForgeServer and Validate; PedalDesigner.slnf for tests |
| AA-25 | unsupported | PD_SETTINGS_DIR override; test shown failing once |
| AA-29 | unsupported | Cli csproj InvariantGlobalization, TieredCompilation=false |
| AA-30 | unsupported | Validate baseline in S-002 |
| AA-32 | unsupported | provenance in D-018; bench/render fail on non-finite |
| AA-36, AA-38 | unsupported | acknowledged unmeasured defaults, G-005 route; listed in the final report |
| AA-37 | unsupported | S-009 action 0a DC check |
| AA-41 | unsupported | key material withheld until answers (D-018) |
| AA-42 | unsupported | G-LISTEN precondition |
| AA-47 | unsupported | D-018 amendment fallback |
| AA-54 | unsupported | fresh instance via the same reset path |
| AA-58 | unsupported | id lists split; limits looked up and recorded in S-002 |
| AA-18 | contradicted | one package list (ENVIRONMENT, cmake-ci.yml) |
| AA-19 | contradicted | SDK by plain git clone |
| AA-22 | contradicted | threading contract stated |
| AA-39 | contradicted | pre-flight bench is --seconds 2; --seconds < 2 refused |
| AA-43 | contradicted | D-018 narrows A-008; reported to owner |
| AA-45 | contradicted | accepted_red excludes T-080..T-082 |
| AA-46 | contradicted | polling cap 250 min > job timeout 240 |
| AA-51 | contradicted | demos without --fade; D-003 corrected |
| AA-52 | contradicted | G-005 trigger extended |
| AA-53 | contradicted | register rows marked superseded; R-008 corrected |
