# The validation check fails on a new failing circuit

`scripts/validate_check.sh` compares the failing circuits of `SpiceForge.Validate` with `ci/validate_baseline.txt` and fails
only on a circuit that is not listed there. A check that cannot fail proves nothing, so a throwaway commit showed it failing.

- Demo commit: `11d523ba6c367a850fb1646f3d0d403cd94aa55e` (reverted in the commit that follows it). It copied
  `Dependencies/LiveSPICE/Tests/Unstable/Fuzz Face.schx` to `Fuzz Face demo copy.schx`, a second circuit that fails as the original does.
- Run: <https://github.com/qualitycoding/pedal-designer/runs/150196522312> (job `test (ubuntu-24.04)`, conclusion `failure`).
- Annotation: `validate-check`: `failing circuit not in ci/validate_baseline.txt: Unstable/Fuzz Face demo copy`.
- The same run's baseline step listed only the two known failures: `Unstable/Fuzz Face` and `Unstable/Triode stage`.

On the real tree the check passes: the run at `ce6cc4f` finished green on Linux with `circuits=20` and only the two baseline failures.
