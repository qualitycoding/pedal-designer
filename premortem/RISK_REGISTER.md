# Risk register

Columns: ID | Description | Lens | Severity | Likelihood (conditions) | Root cause | Traces to | Failure path | Status | Mitigation (cost: tests, steps, gates)

| ID | Description | Lens | Severity | Likelihood | Root cause | Traces to | Failure path | Status | Mitigation |
|---|---|---|---|---|---|---|---|---|---|
| R-001 | Project reference graph could be built with a cycle (Core and Server) | implementer misinterpretation | High | remote (the amendment is misread) | cold-read pass 5 item 1, amended without a further independent pass | S-003 action 1 | implementer adds Server reference to Core; build fails; S-003 blocked | mitigated (amendment) | S-003 action 1 states the graph (0 tests, 0 steps, 0 gates) |
| R-002 | Shell scripts checked out with CRLF on windows-2022 | dependency drift | High | remote (`.gitattributes` rule not applied) | cold-read pass 5 item 2 | S-001 action 5, S-004, S-009 | bash fails on `\r`; T-021..T-024 red on Windows | mitigated (amendment) | `*.sh text eol=lf` plus a Done-when check (0, 0, 0) |
| R-003 | Template layout mismatch between S-004 and S-009 | implementer misinterpretation | High | remote | cold-read pass 5 item 3 | S-004 action 3, T-020, T-028 | S-009 rewrites the template; T-020/T-028 fail | mitigated (amendment) | S-004 action 3 fixes layout and `IPLUG2_DIR` (0, 0, 0) |
| R-004 | Fixture topology claim C-016 (single-source, traced by hand) is wrong, so T-010/T-011/T-023 references do not match the schematics | invalid research assumptions | High | remote (hand trace and R5 re-trace both wrong) | no LiveSPICE build in planning (D-009) | C-016, T-010, T-011, T-023 | engine is correct but the test fails; implementer halts | open | S-003 On failure routes a +6 dB or topology mismatch to TEST_CHALLENGE.md (0, 0, 0) |
