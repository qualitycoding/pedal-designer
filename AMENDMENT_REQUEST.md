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

# Amendment request AR-003 (new tests to freeze; not a change to a frozen test, so work is not halted)
- Items: tests_extra/test_adversarial.py (all), tests_extra/test_export_runtime.py::test_nan_infinite_and_huge_host_values_do_not_reach_the_engine and ::test_pot_position_that_is_not_from_0_to_1_is_refused_by_export, with tests_extra/cpp/pd_dsp_tests.cpp mode `hostile`.
- Evidence: reviews/ADVERSARIAL_REVIEW.md A-001 to A-004; CI at the S-ADVERSARIAL commits, both runners.
- Proposed change: freeze these as `T-0nn` tests under tests/ (D-016) so that a later change that lets NaN reach the engine, accepts a pot position outside 0..1, lets a non-zero value underflow to zero or removes the element-depth limit fails the frozen suite.
- Implemented meanwhile: the tests run as tests_extra and are listed in ci/required_extra.txt.
