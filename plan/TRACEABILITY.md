# Traceability: success criteria -> tests -> steps

## Success criteria (measurable)

| ID | Criterion | Source |
|---|---|---|
| SC-1 | RKM shorthand and SI forms are accepted for component values, wrong forms refused | A-008, D-005 |
| SC-2 | The live engine agrees with ngspice references to -80 dB on the fixture circuits | A-008 (live audio), D-011 |
| SC-3 | Pots and switches are live, independently addressable inside blocks, and processing stays within the real-time budget on each CI runner | A-008, A-016, D-006 |
| SC-4 | Pre-flight checks report the D-007 faults in plain English and none on working circuits | A-008, D-007 |
| SC-5 | Blocks can be captured from a selection, placed, and leave the circuit unchanged | A-008, D-006 |
| SC-6 | One-click export produces a VST3 with static named parameters that sounds like the live simulation and passes pluginval | A-005, A-006, A-008, A-009, D-003, D-004, D-008 |
| SC-7 | The editor exposes value entry, pre-flight, block capture and export | A-008 |
| SC-8 | A listener confirms the exported pedals sound right (G-LISTEN) | audio module 3.10, D-015 |
| SC-9 | CI cannot pass silently | Rule 14 |
| SC-10 | Hostile files and names are refused safely | A-017 |

## Tests

| Test | File | Enforces | Step |
|---|---|---|---|
| T-001 | test_values.py | SC-1 | S-005 |
| T-002 | test_values.py | SC-1, SC-10 | S-005 |
| T-003 | test_values.py | SC-1 | S-005 |
| T-004 | test_controls.py | SC-3, SC-5 | S-006 |
| T-005 | test_controls.py | SC-3, SC-5 | S-006 |
| T-006 | test_controls.py | SC-3 | S-003 |
| T-010, T-011 | test_engine_accuracy.py | SC-2 | S-003 |
| T-012 | test_preflight.py | SC-4 | S-007 |
| T-013 to T-017 | test_preflight.py | SC-4 | S-007 |
| T-018 | test_preflight.py | SC-4 | S-007 |
| T-019 | test_preflight.py | SC-4 | S-007 |
| T-020 | test_export.py | SC-6 | S-009 |
| T-021 | test_export.py | SC-6 | S-009 |
| T-022 | test_export.py | SC-6 | S-009 |
| T-023 | test_export.py | SC-6, SC-2 | S-009 |
| T-024 | test_export.py | SC-6 | S-010 |
| T-025 | test_export.py | SC-6 | S-010 |
| T-026 | test_export.py | SC-10 | S-009 |
| T-027 | test_export.py | SC-10 | S-009 |
| T-028 | test_export.py | SC-6 | S-009 |
| T-029 | test_export.py (two functions: parity at 44.1/88.2/96 kHz; rc2 against ngspice at 44.1/96 kHz for both engines) | SC-6, SC-2 | S-009 |
| T-032 | test_export.py | SC-6, SC-3 | S-009 |
| T-033 | test_export.py | SC-6 | S-009 |
| T-030 | test_perf.py | SC-3 | S-011 |
| T-031 | test_perf.py | SC-3, SC-6 | S-011 |
| T-040 | test_blocks.py | SC-5 | S-008 |
| T-041 | test_blocks.py | SC-5, SC-10 | S-008 |
| T-042 | test_blocks.py | SC-10 | S-008 (depth limit implemented in S-003) |
| T-043 | test_preflight.py | SC-10 | S-007 |
| T-044 | test_preflight.py | SC-4 | S-007 |
| T-045 | test_blocks.py | SC-5, SC-10 | S-008 |
| T-050 | test_server_ops.py | SC-1, SC-7 | S-005 |
| T-051 | test_server_ops.py | SC-4, SC-7 | S-007 |
| T-052 | test_server_ops.py | SC-5, SC-7 | S-008 |
| T-053 | test_server_ops.py | SC-6, SC-7 | S-009 |
| T-060 | test_ui_smoke.py | SC-7, SC-1 | S-012 |
| T-061 | test_ui_smoke.py | SC-7, SC-4 | S-012 |
| T-062 | test_ui_smoke.py | SC-7, SC-5, SC-6 | S-012 |
| T-070 | test_listen_bundle.py | SC-8 | S-LISTEN |
| T-080 | test_ci_hygiene.py | SC-9 | S-002 |
| T-081 | test_ci_hygiene.py | SC-9 | S-002 |
| T-082 | test_ci_hygiene.py | SC-9 | S-002 |
| G-LISTEN | plan/GATES.md | SC-8 | S-LISTEN |

Every Done-when test is owned by its step or one of that step's dependencies (skill frozen-test-integrity rule 8): T-040 and T-042 call `preflight`, so S-008 depends on S-007; T-043 is owned by S-007; each step names only tests whose commands exist by then.

## CI platform mapping (protocol 3.9)

| Platform (A-004) | CI job | Notes |
|---|---|---|
| Windows x64 | `test (windows-2022)` | Visual Studio 2022, as iPlug2's own CI (C-023) |
| Linux x64 | `test (ubuntu-24.04)` | pluginval under xvfb (D-004) |
| ARM64, libc variant, oldest toolchain | none | waived by D-012 |

## Intake numeric targets -> gates (skill ci-gate-must-be-able-to-fail rule 11)

| Target | Fails in |
|---|---|
| A-016 mean below 25 % of real time (5.208 us per sample), per runner | T-030 (live), T-031 (export) |
| A-016 at most 0.1 % of blocks above half their duration (after a 1 s warm-up) | T-030, T-031 |
| Engine accuracy -80 dB | T-010, T-011, T-023 |
| C++/C# parity -100 dB | T-022 |
| Listening pass condition (at most 8 of 12) | G-LISTEN |
