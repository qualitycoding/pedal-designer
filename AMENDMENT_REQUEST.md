# Amendment request AR-001 (plan text; not a frozen-test change, so work is not halted)
- Items: plan/DECISIONS.md D-016 and the S-004 pluginval step text in plan/PLAN.md.
- Evidence: GATE-G-004.md (answered `use-software-gl`, 2026-12-11 17:44 UTC), run https://github.com/qualitycoding/pedal-designer/actions/runs/48836052149.
- Proposed change: say that on windows-2022 pluginval runs under Mesa llvmpipe (mesa-dist-win 26.2.4 `release-msvc`, sha256 pinned in .github/workflows/ci.yml), strictness 5, no test skipped; Linux is unchanged (xvfb with Mesa llvmpipe already). Frozen tests are not touched.
- Implemented meanwhile as DEV-006.

# Amendment request AR-002 (plan text; not a frozen-test change, so work is not halted)
- Items: plan/PLAN.md S-010 action 4 (the tests_extra test "where the Fuzz Face warns and the TS-9 does not"), PM4-08.
- Evidence: DEV-010; CI at 07c842aa8e4d80ca968021fce52f062fb9c99bb2 and the next commit, both runners: `capped_steps` of a 2 s `pd bench` is 365 for `tests/fixtures/circuits/fuzz_face.schx` and for `Dependencies/LiveSPICE/Tests/Unstable/Fuzz Face.schx`, 0 for `ts9.schx`; pre-flight gave no `NEWTON_CAPPED` for the fixture.
- Proposed change: name a circuit and input that really cap above 0.1 % of steps in the measured second, or change the threshold or the bench's measured window; until then the plan says the Fuzz Face warns and the data say it does not.
- Implemented meanwhile as DEV-010.
