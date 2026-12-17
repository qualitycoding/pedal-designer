# Settings-folder test shown failing (S-003 action 6a)

`tests_extra/test_pd_cli.py::test_settings_folder_is_not_spiceforges` must fail when the settings folder is still
SpiceForge's, so that it can be trusted when it passes.

- Demonstration commit `ec15a2107db0a8ad0e57ff0a1fc644ea45c5039b`: `SpiceForgeServer/ServerOptions.cs` with the folder name `SpiceForge` (the upstream value) instead of `PedalDesigner`; nothing else changed from the passing commit `693c769e00068939da13afc85aa18c0d6a4ce588`.
- Run: https://github.com/qualitycoding/pedal-designer/actions/runs/48823672869 (attempt 1).
  - ubuntu-24.04: conclusion failure, at step 15 "Frozen suite and tests_extra". The `extra-passed` annotation lists five tests_extra testcases; `test_settings_folder_is_not_spiceforges` is not among them (it is the sixth, and it passed on the commit before).
  - windows-2022: conclusion success; the test is skipped there (listed `skip-ok` in `ci/required_extra.txt`, because .NET resolves ApplicationData without reading APPDATA).
- The demonstration commit was reverted at once by the commit that adds this file; the passing state is `PedalDesigner`.
