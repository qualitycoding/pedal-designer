# Amendment request AR-001 (plan text; not a frozen-test change, so work is not halted)
- Items: plan/DECISIONS.md D-016 and the S-004 pluginval step text in plan/PLAN.md.
- Evidence: GATE-G-004.md (answered `use-software-gl`, 2026-12-11 17:44 UTC), run https://github.com/qualitycoding/pedal-designer/actions/runs/48836052149.
- Proposed change: say that on windows-2022 pluginval runs under Mesa llvmpipe (mesa-dist-win 26.2.4 `release-msvc`, sha256 pinned in .github/workflows/ci.yml), strictness 5, no test skipped; Linux is unchanged (xvfb with Mesa llvmpipe already). Frozen tests are not touched.
- Implemented meanwhile as DEV-006.
