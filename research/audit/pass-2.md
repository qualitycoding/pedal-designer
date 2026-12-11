# Assumption audit 4.7, pass 2 (T2, fresh context, opus), 2026-12-11

Seventeen findings (unsupported = 9, contradicted = 8). Every pass-1 fix not named below was confirmed.

| # | Class (auditor's report) | Item | Disposition |
|---|---|---|---|
| 1-2 | contradicted (1), unsupported (2) | AA-41: blindness breaks T-070 and the key route | two evidence branches (D-018); T-070 runs in build_all.sh and in ci.yml once both branches exist; step 9 reads the key branch |
| 3 | contradicted | AA-42 response not allowed | question 0, response `proceed-without-build` |
| 4 | contradicted | AA-08 G-004 options | `use-software-gl` added to G-004 |
| 5 | contradicted | AA-25 test inverted | empty PD_SETTINGS_DIR, upstream file holds 4x/sinc, preview must be 8/8/linear; shown failing with the folder move reverted |
| 6 | contradicted | AA-32 render/recovery | render exit 6 on non-finite; `recoveries` count makes harness and bench exit 6 |
| 7 | unsupported | pre-flight bench on faulty circuits; S-010 order | bench only when there are no errors; BENCH_FAILED and BENCH_SKIPPED codes; S-010 depends on S-011 |
| 8 | contradicted | AA-13 probe branch | probe workflow committed and reverted on the impl branch |
| 9 | unsupported | AA-37 DC output | `render --dc-out` |
| 10 | unsupported | AA-22 allocation in OnReset | OnReset allocates nothing; allocation test includes OnReset |
| 11 | unsupported | AA-30 baseline | S-002 Done-when runs Validate dynamic on the import commit |
| 12 | unsupported | AA-43 owner notice | A-008 annotated; README limitation |
| 13 | unsupported | AA-46 queue time | cap counted from started_at; queued 60 min is BLOCKED |
| 14 | contradicted | AA-53 register | R-075 restored; R-042/057/064 status; R-088 and R-008 corrected |
| 15 | contradicted | AA-19 stale text | clause removed; "documented dependencies" now points at ENVIRONMENT list |
| 16 | unsupported | AA-17 slnf | ci/test_projects.txt with per-project dotnet test |
| 17 | unsupported | AA-14 remedy | BLOCKED.md quotes the error, names protection rules or org policy |
