# Plan: Pedal Designer (fork of SpiceForge with RKM entry, pre-flight checks, blocks and per-design VST3 export)

**STATUS: READY** (residual risk R-098 accepted by the owner in GATE-PREMORTEM-r2.md, 2026-12-11: the round-6 and pass-4 amendments were not independently reviewed)

- Profiles: software (audio flag); rigour standard; hobby project; integration route pull request.
- Claims: 35 (verified 11, corroborated 20, single-source 4).
- Tests: 47 frozen test ids / 99 testcases (values, controls, engine accuracy, pre-flight, blocks, export and parity, performance, server ops, UI smoke, listening bundle, CI hygiene); all red against the stub (96 failures, 3 setup errors).
- Steps: 20 (S-000 to S-KNOW). Gates: 5 defined (G-002, G-003, G-004, G-005, G-LISTEN); G-001 and G-INT not applicable; plus the planning escalation GATE-PREMORTEM-r1 (answered) and -r2 (answered: accept-residual-risk).
- Risks: 138 (Critical 28, High 30, Medium 68, Low 12); none open; R-098 accepted by the owner.
- Assumption audit: confirmed 36, falsified 24, unverifiable 31 (premortem/ASSUMPTION_AUDIT.md).
- Review steps: S-REVIEW, S-ADVERSARIAL; S-MUTATE omitted by D-013.
- Loops against bounds: research 3/6; cold read 5/5; pre-mortem 6 (5 + 1 granted by override-round-limit); assumption audit 4 (3 + 1 granted).

Reading order: HANDOFF.md, then this file, then plan/DECISIONS.md (interfaces and decision rules), plan/GATES.md, plan/ENVIRONMENT.md, plan/TRACEABILITY.md.

Conventions used in every step:
- `$PD` means the published `pd` command: on Linux `dotnet artifacts/pd/pd.dll`, on Windows `dotnet artifacts/pd/pd.dll` as well (framework-dependent publish, D-009). It is produced by `dotnet publish PedalDesigner.Cli -c Release -o artifacts/pd`.
- "The frozen suite" means `python -m pytest tests -p no:cacheprovider --junitxml=artifacts/junit.xml` with `PD_CLI="$PD"`. A step's Done-when names the tests that must pass; other tests may still fail until their own step.
- Test ids from JUnit: `scripts/junit_annotations.py` reads each testcase name, finds `T(\d{3})` tokens, expands `T<a>_to_T<b>` and `T<a>_T<b>` to every id from a to b, prints ids as `T-nnn`, and lists an id as passed only when every testcase carrying it passed (any failed or errored parameter puts the id in `failed`).
- "CI green for T-x" means: on the head commit of `impl-20261210T175941Z-pedal-designer`, both `test (ubuntu-24.04)` and `test (windows-2022)` check runs have completed and each run's `passed` annotation lists every test id named (D-016), quoted in EXECUTION_LOG.md with the head SHA (skill ci-gate-must-be-able-to-fail rule 10). Tests owned by later steps may still fail (D-016 "Allowed red").
- All Python commands run with `PYTHONDONTWRITEBYTECODE=1` so no bytecode lands in `tests/`.
- Every commit message ends with the attribution lines in HANDOFF.md. Commit and push after every step (Rule 6), then `git ls-remote origin refs/heads/impl-<run_id>` must equal `git rev-parse HEAD`.

### S-000 Environment and access verification
- Tier: T4
- Profile: software
- Depends on: none
- Inputs: plan/ENVIRONMENT.md; HANDOFF.md
- Actions:
  1. `git fetch origin gen-20261210T175941Z-pedal-designer && git checkout -b impl-20261210T175941Z-pedal-designer origin/gen-20261210T175941Z-pedal-designer` (the run id is `20261210T175941Z-pedal-designer`; the branch name is written out in full, so nothing is substituted).
  2. Create `EXECUTION_LOG.md` with the header `| UTC time | Step | Attempt | Outcome | Commit | Note |` and `DEVIATIONS.md` with the header `# Deviations`.
  3. Run the "Required everywhere" setup commands in plan/ENVIRONMENT.md; record each exit status in EXECUTION_LOG.md. Run the "Required for local builds" commands too and record the result; when one fails, the implementer uses the CI-only route (D-009) and logs it, which is not a halt.
  4. Check access: `git push --dry-run origin HEAD:refs/heads/impl-20261210T175941Z-pedal-designer`, `git push --dry-run https://github.com/qualitycoding/Lessons HEAD:refs/heads/probe-dry-run` and the same for `https://github.com/qualitycoding/knowledge` each exit 0 (dry runs create nothing); then push to the impl branch one commit adding `.github/workflows/probe.yml` (containing only `on: workflow_dispatch` and one `echo` job) and, at once, a second commit reverting it (lesson L-20261210T182100Z: no probe branches); a refused push means the credential lacks workflow scope: BLOCKED.md (AA-13); `git ls-remote https://github.com/qualitycoding/skills` exits 0 and `git -C <shallow clone> cat-file -e 43f439531341b8a2f1168d195572d4a8961d4dff` succeeds after `git clone --filter=blob:none https://github.com/qualitycoding/skills` (if it fails, S-LISTEN halts with BLOCKED.md before copying the scripts); probe each URL in plan/ENVIRONMENT.md "Hosts" with `curl -s -m 10 -o /dev/null -w '%{http_code}' <url>` and write the codes into EXECUTION_LOG.md with every difference from the planning record (lesson L-20261105T220500Z; skill plan-external-dependency-probe rule 6).
  5. Verify the freeze: `sha256sum -c tests/FROZEN_MANIFEST.sha256` exits 0.
- Outputs: EXECUTION_LOG.md, DEVIATIONS.md, branch impl-20261210T175941Z-pedal-designer on the remote
- Evidence produced: none
- Done when: the commands of action 3 (required everywhere), the push dry-runs, `ls-remote` and `cat-file` of action 4, and action 5 exit 0 (curl probes only record a code, `000` for a failed connection); EXECUTION_LOG.md exists with one row whose Outcome is `pass`; `git ls-remote origin refs/heads/impl-20261210T175941Z-pedal-designer` equals `git rev-parse HEAD`.
- Checkpoint: EXECUTION_LOG.md row for S-000
- On failure: halt and write BLOCKED.md listing exactly what is missing; start no delivery step. A host difference with a recorded fallback is logged, not a halt.
- Gate: none
- Relevant decisions/claims: D-009, C-021, C-022
- Lessons applied: L-20261105T220500Z-probe-reachability-and-reprobe-before-download-steps, L-20261004T102007Z-sandbox-reset-lost-working-tree, L-20261210T182100Z-probe-branch-cannot-be-deleted
- Exclusive resources: none

### S-001 Import SpiceForge as the base
- Tier: T3
- Profile: software
- Depends on: S-000
- Inputs: plan/DECISIONS.md D-002, D-010; plan/ENVIRONMENT.md pins
- Actions:
  1. `git remote add upstream https://github.com/mikeoliphant/SpiceForge && git fetch upstream 73b0f3f04f512b176db4f7f6ab7d9587c00e26bd`
  2. `git merge --allow-unrelated-histories --no-ff -m "Import SpiceForge 73b0f3f as the base (D-002)" -m "<the two attribution lines from HANDOFF.md>" FETCH_HEAD`. Resolve conflicts: in `.gitignore` and `.gitattributes` keep the union of lines and then check `git check-ignore -q artifacts .venv build` exits 0; any conflict in another file except README.md is logged in DEVIATIONS.md. Resolve `README.md` keeping SpiceForge's README text below a new first section titled "Pedal Designer" that says: what this fork adds (RKM entry, pre-flight checks, blocks, per-design VST3 export), that it is based on SpiceForge by Mike Oliphant (MIT) and LiveSPICE by Dillon Sharlet (MIT), and the version-1 limitations (no macOS; op-amp-at-rail and BJT-saturation warnings not implemented; no binary releases).
  3. `git submodule update --init --recursive` and record `git submodule status --recursive` in EXECUTION_LOG.md; the LiveSPICE commit must be `b4403c107a989813409424651eddfd400472f953` and ComputerAlgebra `20634f1c2465471133abb166a26b321e0003fe5b`.
  4. Create `docs/UPSTREAM_CHANGES.md` with the header `| File | Change | Reason (D-###) |`; every later edit of a file that came from upstream adds a row.
  5. Append `*.sh text eol=lf` and the following to the merged `.gitattributes` (create it if absent) `tests/** text eol=lf` and `tests/**/*.f64 binary` and `tests/**/*.schx text eol=lf` (skill frozen-test-integrity rule 6), then `git add --renormalize tests` and confirm `sha256sum -c tests/FROZEN_MANIFEST.sha256` still exits 0.
  6. Remove upstream's workflows (`git rm .github/workflows/*.yml`; SpiceForge's build.yml uses `-latest` labels and its release.yml publishes releases, which this plan does not do), recording each in docs/UPSTREAM_CHANGES.md and DEVIATIONS.md; S-002 writes this repository's own workflow.
  7. Find the window title and About text with `grep -rn "SpiceForge" SpiceForgeServer/About.cs SpiceForgeServer/EditorWindow.cs SpiceForgeWebUI/src --include=*.cs --include=*.ts --include=*.html`; change the user-visible title and About heading to "Pedal Designer (based on SpiceForge)", listing each edited file in docs/UPSTREAM_CHANGES.md; keep SpiceForge's LICENSE and CREDITS.md; append to CREDITS.md a section "Pedal Designer additions" listing iPlug2 (zlib-style), the VST3 SDK (MIT) and ngspice (BSD-3-Clause, test references only).
- Outputs: merged tree; docs/UPSTREAM_CHANGES.md; .gitattributes; README.md; CREDITS.md
- Evidence produced: none
- Done when: `test "$(git log --oneline | grep -c 'Import SpiceForge 73b0f3f')" = 1`; `git submodule status --recursive` shows the two pinned commits; `sha256sum -c tests/FROZEN_MANIFEST.sha256` exits 0; `test -s docs/UPSTREAM_CHANGES.md`; `test -z "$(ls .github/workflows 2>/dev/null)"`; `git check-attr eol -- x.sh` prints `eol: lf`.
- Checkpoint: EXECUTION_LOG.md row; commit pushed
- On failure: if the fetch of the pinned commit fails, retry 3 times with 10 s back-off, then halt with BLOCKED.md. Never substitute a different commit.
- Gate: none
- Relevant decisions/claims: D-002, D-010, C-001, C-003
- Lessons applied: skill frozen-test-integrity rule 6 (CRLF in hash manifests)
- Exclusive resources: none

### S-002 CI workflow
- Tier: T3
- Profile: software
- Depends on: S-001
- Inputs: plan/ENVIRONMENT.md (runner labels, action pins); plan/DECISIONS.md D-009, D-012
- Actions:
  1. Write `.github/workflows/ci.yml` with one job `test` (name `test (${{ matrix.os }})`), `strategy: {fail-fast: false, matrix: {os: [ubuntu-24.04, windows-2022]}}`, `runs-on: ${{ matrix.os }}`, `defaults: {run: {shell: bash}}`, `env: {RUNNER_CLASS: ${{ matrix.os }}, PYTHONDONTWRITEBYTECODE: 1}`, `permissions: {contents: read, checks: write}`, triggered on `push` and `pull_request`, with a `concurrency` group `ci-${{ github.ref }}`. Steps, each `run:` starting with `set -euo pipefail`:
     1. `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` with `submodules: recursive` and `persist-credentials: false` (PM2-19);
     2. `actions/setup-dotnet@0f4a354dd5547a28c70b7853dbd95d5b67886e73` with `dotnet-version: 10.0.x`; `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` with `node-version: 22`; `actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97` with `python-version: '3.12'`;
     3. `sha256sum -c tests/FROZEN_MANIFEST.sha256`;
     4. Linux only: `sudo apt-get update && sudo apt-get install -y ngspice xvfb ninja-build` (and, for D-008's checks, `pkg-config`) plus the iPlug2 Linux package list in plan/ENVIRONMENT.md (iPlug2 cmake-ci.yml 975-998 at 533d99d; AA-18) (copied into the workflow in S-004);
     5. `cd SpiceForgeWebUI && npm ci && npm run build`;
     6. Windows: `dotnet build SpiceForge.slnx -c Release`; Linux: `dotnet build SpiceForgeServer -c Release && dotnet build SpiceForge.Validate -c Release` (upstream build.yml builds the whole solution only on Windows; AA-17); create `ci/test_projects.txt` (the test `.csproj` paths `dotnet test` runs, one per line; D-016 xUnit); then `if [ -d PedalDesigner.Cli ]; then dotnet publish PedalDesigner.Cli -c Release -o artifacts/pd; fi` (the project exists from S-003; before it, the pytest step reports every pd-based test as failed, which is allowed red);
     7. `python -m pip install -r tests/requirements.txt` and `python -m playwright install --with-deps chromium` (Linux) or `python -m playwright install chromium` (Windows);
     8. iPlug2 cache (added in S-004): `actions/cache@55cc8345863c7cc4c66a329aec7e433d2d1c52a9` keyed `iplug2-533d99d-vst3-v3.8.1_build_84-${{ matrix.os }}` over `~/.cache/pedal-designer`, then `tools/ci/fetch_iplug2.sh` (written in S-004) which prints `IPLUG2_DIR=<path>` to `$GITHUB_ENV`;
     9. pluginval (added in S-004): download `https://github.com/Tracktion/pluginval/releases/download/v1.0.4/pluginval_<Linux|Windows>.zip` into `$RUNNER_TEMP/pluginval`, check its SHA-256 against plan/ENVIRONMENT.md with `sha256sum -c`, unzip, locate the binary with `find "$RUNNER_TEMP/pluginval" -type f \( -name pluginval -o -name pluginval.exe \)` (exactly one hit, else fail), `chmod +x` it, and write to `$GITHUB_ENV`: on Linux `PLUGINVAL_BIN=<that path>` and `PLUGINVAL=$PWD/tools/ci/pluginval.sh`; on Windows `PLUGINVAL=$(cygpath -m <that path>)`;
     10. `if: always()` step: `unset PYTEST_ADDOPTS PYTEST_PLUGINS; rc=0; PD_CLI="dotnet artifacts/pd/pd.dll" python -m pytest tests -p no:cacheprovider --junitxml=artifacts/junit.xml || rc=$?`; then, when `tests_extra/` exists, `PD_CLI="dotnet artifacts/pd/pd.dll" $WRAP python -m pytest tests_extra -p no:cacheprovider --junitxml=artifacts/junit-extra.xml || rc=$?` (`WRAP="setarch -R"` on Linux, empty on Windows); then `if [ "$rc" -ne 0 ]; then python scripts/check_allowed_red.py artifacts/junit.xml artifacts/junit-extra.xml ci/accepted_red.txt; fi` (a missing JUnit file is a failure; PM3-07); then `python scripts/check_required_extra.py artifacts/junit-extra.xml ci/required_extra.txt` once `ci/required_extra.txt` lists anything (D-016); files in `tests_extra/` start with `sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tests"))` so they can import `conftest` helpers);
     11. `if: always()` step `python scripts/assert_tests_ran.py artifacts/junit.xml` (written in this step): exits 1 when the file is missing or reports zero tests (skill ci-gate-must-be-able-to-fail rule 8);
     11a. `if: always()` step `python scripts/check_frozen_scope.py artifacts/junit.xml` (written in this step; D-016 "Scope of the frozen suite");
     12. `if: always()` step `python scripts/junit_annotations.py artifacts/junit.xml` (written in this step): prints `::notice title=passed::` and `::notice title=failed::` lines listing test ids, with `${{ github.sha }}` (D-016);
     12a. Linux only, `if: always()`: `scripts/validate_baseline.sh`, which runs `dotnet run -c Release --project SpiceForge.Validate -- dynamic` under `time`, writes its output and exit code to `artifacts/validate-baseline.log`, prints `::notice title=validate-baseline::` lines with the duration, exit code and failing case names (split as D-016 does for id lists; audit pass 4) and exits 0 only after that log is written (a recorded measurement, not a check; exit 1 if the log could not be written) (baseline for S-006; AA-30); S-006 later adds the blocking version of this step.
     13. `if: always()` `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` uploading `artifacts/junit.xml` and, when present, `artifacts/junit-extra.xml` and `artifacts/validate-baseline.log` as `junit-${{ matrix.os }}` with `if-no-files-found: error`.
  2. Write `scripts/assert_tests_ran.py` (parses the JUnit XML; prints the counts; exits 1 if `tests == 0` or the file is absent) and `scripts/junit_annotations.py`; show `assert_tests_ran.py` fails on an empty JUnit file and passes on one with a test case, committing both outputs to `docs/ci/assert_tests_ran_check.txt` (rule 7).
  3. Run `python -m pytest tests/test_ci_hygiene.py` locally.
- Outputs: .github/workflows/ci.yml; scripts/validate_baseline.sh; scripts/assert_tests_ran.py; scripts/junit_annotations.py (also `extra-passed`/`extra-skipped`); scripts/check_frozen_scope.py; scripts/check_allowed_red.py; ci/accepted_red.txt (initially every frozen testcase node id except those owned by S-002 itself, T-080 to T-082 (AA-45), each marked `owner-step: S-xxx` from TRACEABILITY.md; D-016); scripts/check_required_extra.py; ci/required_extra.txt (created empty); docs/ci/assert_tests_ran_check.txt (each of the three scripts shown failing once and passing once)
- Evidence produced: T-080, T-081, T-082
- Done when: ci.yml step 12a has run on the S-002 head (SpiceForge sources equal to the S-001 import) and EXECUTION_LOG.md records its failing cases and duration (AA-30); T-080, T-081, T-082 pass locally; docs/ci/assert_tests_ran_check.txt shows one non-zero and one zero exit; both check runs exist for the pushed head SHA and the `passed` and `failed` annotations of each run together list all 47 distinct test ids, and `assert_tests_ran.py` prints a testcase count of 99 (most failing: allowed red, D-016).
- Checkpoint: EXECUTION_LOG.md row with the CI run URL and head SHA
- On failure: a workflow syntax error is fixed and re-pushed; `dotnet restore` failing follows the D-009 decision rule.
- Gate: none
- Relevant decisions/claims: D-009, D-012, C-023, C-024, C-027
- Lessons applied: skill ci-gate-must-be-able-to-fail (rules 3, 7, 8, 10), L-20261028T215000Z-vst3-validator-not-in-local-suite, L-20261203T101900Z-popen-breaks-the-windows-build
- Exclusive resources: none

### S-003 The `pd` command: render, controls, serve, server-op
- Tier: T2
- Profile: software
- Depends on: S-002
- Inputs: plan/DECISIONS.md Interfaces; SpiceForgeRenderer/Program.cs; SpiceForgeServer/Api.cs
- Actions:
  1. Create projects `PedalDesigner.Core` (class library, net10.0, references SpiceForge, Circuit, ComputerAlgebra, Util only) and `PedalDesigner.Cli` (console, assembly name `pd`), add both to `SpiceForge.slnx`. Reference graph (no cycles): SpiceForgeServer references PedalDesigner.Core (and, from S-009, PedalDesigner.Export); PedalDesigner.Cli references Core, Export (from S-009) and SpiceForgeServer. Core never references the server: `Preflight.Run` and `Blocks` take the circuit-check result and the library folder as parameters, which the server ops and `pd` pass in; if `CircuitChecker` cannot be called from the server side that way, its logic is copied into Core and the copy recorded in docs/UPSTREAM_CHANGES.md.
  2. Implement the dispatcher (subcommands are registered as their steps add them; an unregistered subcommand exits 2) with the exit codes in Interfaces (0, 2, 4, 5, 6; never 3) and JSON output with `System.Text.Json`; every exception is caught at the top and reported as exit 6 with the message, except input errors (malformed XML, unknown types, bad values), which are exit 4. Load schematics with an `XmlReaderSettings` that sets `DtdProcessing = Prohibit` and `XmlResolver = null` (T-043).
  3. `render` (with `--rate`, `--pot-ramp`, `--switch-at` as in Interfaces): reuse SpiceForgeRenderer's logic (move its argument handling into `PedalDesigner.Core.Render` and call it from both the renderer and `pd`), reading and writing raw little-endian float64 at 48 kHz, LinearOversampler, 8x unless `--oversample`, iteration cap 8, no pot ramp.
  4. `controls`: list pots and switches as SchematicProcessor does (names are qualified from S-006 on).
  5. `server-op`: construct the server's op table (`Api`) without the WebSocket host and call one op; `serve`: start SpiceForgeServer with `--open none --audio None --port <p>` and print `URL: <url>` once listening.
  5a. In the same pre-pass, refuse with exit 4 any `Type` or `_Type` attribute whose assembly-qualified name does not resolve, by name lookup in the Circuit and ComputerAlgebra assemblies only (never `Type.GetType` over all assemblies), to a type assignable to `Circuit.Element` or `Circuit.Component` (T-043 `unknowntype.schx`).
  6. In the one schematic loader shared by every subcommand, run a pre-pass with `XmlReader` (DTDs prohibited, no resolver) that counts the nesting depth of `Component` elements whose `_Type` starts with `Circuit.Circuit,` and refuses depth above 64 with exit 4 before any deserialisation (T-042).
  6a. Change Pedal Designer's simulation defaults to linear, 8x, cap 8 in SpiceForgeServer/SettingsStore.cs (lines 71-78 at 73b0f3f), the fallbacks in Simulating/Simulation.cs (309-312) and SpiceForgeWebUI/src/simulation.ts (857-859), and move the settings folder to `PedalDesigner` in ServerOptions.cs (line 24), each recorded in docs/UPSTREAM_CHANGES.md (D-003; PM2-01, PM4-07, PM5-03); add a `PD_SETTINGS_DIR` override of the settings folder in ServerOptions (for test isolation; AA-25) and a tests_extra test that runs without `PD_SETTINGS_DIR`, with HOME and XDG_CONFIG_HOME (Linux) or APPDATA and LOCALAPPDATA (Windows) pointed at a temporary folder whose upstream `SpiceForge/server-settings.json` holds 4x/sinc and checks that `export.engineSettings` with no `sim` reports `preview` as 8/8/linear, listed in `ci/required_extra.txt` for ubuntu-24.04 only, with a `skip-ok` line for windows-2022 (on Windows .NET resolves ApplicationData through SHGetKnownFolderPath, ignoring APPDATA, so the redirect cannot work there; audit pass 4, PM6-09); the test is shown failing once on Linux with the folder move reverted (log in docs/ci/).
  7. `dotnet publish` must place the built editor (SpiceForgeWebUI's build output) in `artifacts/pd/wwwroot`, where the server looks by default (ServerOptions `--webRoot`); add a `Content` include to PedalDesigner.Cli.csproj, and set `<InvariantGlobalization>true</InvariantGlobalization>` and `<TieredCompilation>false</TieredCompilation>` there as SpiceForgeServer.csproj does (AA-29).
- Outputs: PedalDesigner.Core/, PedalDesigner.Cli/, SpiceForge.slnx, docs/UPSTREAM_CHANGES.md rows
- Evidence produced: T-006, T-010, T-011
- Done when: CI green for T-006, T-010, T-011 on both runners (T-042 and T-043 also call `preflight`, so they are owned by S-007 and S-008).
- Checkpoint: EXECUTION_LOG.md row with head SHA
- On failure: T-010/T-011 missing -80 dB: decision rule in plan/DECISIONS.md (halt at G-005 with figures); a sign-inverted output (error near +6 dB), or any miss with `capped_steps == 0` whose error is smooth over time, is first re-checked by tracing the fixture's wiring again and running the ngspice netlist with the traced topology; a topology difference means claim C-016 is wrong: write TEST_CHALLENGE.md, do not edit the test (PM-25).
- Gate: G-005 only through the decision rule
- Relevant decisions/claims: D-003, D-009, D-011, C-012, C-013, C-016, C-017, C-019, C-031
- Lessons applied: L-20261104T100000Z-reproduce-latent-parsers-standalone, L-20261008T151500Z-reasoned-expected-value-wrong
- Exclusive resources: none

### S-004 iPlug2 shell spike (VST3 on both runners)
- Tier: T2
- Profile: software
- Depends on: S-002
- Inputs: plan/DECISIONS.md D-004; plan/ENVIRONMENT.md iPlug2 package list
- Actions:
  1. Write `tools/ci/fetch_iplug2.sh`: clone iPlug2 into `~/.cache/pedal-designer/iPlug2-533d99d` with `git clone https://github.com/iPlug2/iPlug2 <dir> && git -C <dir> checkout 533d99def597952eb046becd70c86adc34090ff2` if absent, then fetch the SDK without iPlug2's script (which deletes the SDK's `.git`, so its commit could not be checked; PM-08): `git clone --branch v3.8.1_build_84 https://github.com/steinbergmedia/vst3sdk <dir>/Dependencies/IPlug/VST3_SDK.tmp`, `if ! test "$(git -C <dir>/Dependencies/IPlug/VST3_SDK.tmp rev-parse HEAD)" = 3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96; then exit 1; fi`, `git -C <dir>/Dependencies/IPlug/VST3_SDK.tmp submodule update --init base pluginterfaces public.sdk cmake`, log `git submodule status` of it in EXECUTION_LOG.md, then replace `VST3_SDK` (keep iPlug2's placeholder README out of the way) by renaming the verified folder; all fetching goes into a temporary folder first and is renamed into place; this CI script takes no lock (CI jobs run it once, sequentially; Git Bash has no `flock`), unlike `pd`'s own fetch (D-008 Cache; PM5-15); print `IPLUG2_DIR=<dir>`.
  2. Write `tools/ci/pluginval.sh`: first line `#!/usr/bin/env bash`, then `exec xvfb-run -a "$PLUGINVAL_BIN" "$@"`.
  3. Write the template `PedalDesigner.Export/Template/` in D-008's layout (`CMakeLists.txt`, `config.h`, `src/Plugin.hpp` with `constexpr int kNumParams = 1;`, `src/Plugin.cpp`; `harness/` absent until S-009), whose `CMakeLists.txt` takes the iPlug2 folder from `-DIPLUG2_DIR=<path>` (passed by ci.yml from `fetch_iplug2.sh`'s output and by `pd export build`), as a minimal iPlug2 effect named `PdTemplate` (one pot parameter passing audio through gain), with IGraphics and a knob, and a CI job step that configures and builds its VST3 target with CMake: on Linux `-G Ninja`; on Windows the generator `"Visual Studio 17 2022" -A x64` (run `cmake --list-presets` in iPlug2's folder and log it; use its `windows-vs2022` preset only if listed). Then assert the bundle and its binary exist (`PdTemplate.vst3/Contents/x86_64-linux/PdTemplate.so` or `PdTemplate.vst3/Contents/x86_64-win/PdTemplate.vst3`) and run `"$PLUGINVAL" --strictness-level 5 --timeout-ms 120000 --validate <bundle>`.
  3a. In fetch_iplug2.sh, on Windows convert the directory with `cygpath -m` before writing `IPLUG2_DIR` to `$GITHUB_ENV`; give both scripts mode 100755 (`git update-index --chmod=+x`).
  3b. Add ci.yml steps 8 and 9 (S-002 text).
  4. Copy the iPlug2 Linux package list in plan/ENVIRONMENT.md (iPlug2 cmake-ci.yml 975-998 at 533d99d; AA-18) into ci.yml step 4; log the OpenGL version string on both runners (D-018).
- Outputs: tools/ci/fetch_iplug2.sh, tools/ci/pluginval.sh, PedalDesigner.Export/Template/, ci.yml additions
- Evidence produced: none (spike; the frozen T-024 runs in S-010)
- Done when: on both runners, the template's bundle binary exists and pluginval prints `SUCCESS` and `Num plugins found: 1` (CI log quoted with the head SHA in EXECUTION_LOG.md).
- Checkpoint: EXECUTION_LOG.md row
- On failure: follow D-004's rule: after following the plan/ENVIRONMENT.md iPlug2 package list, a Linux VST3 build that still fails switches the shell to DPF, recorded in DEVIATIONS.md, and halts at G-004 before S-010.
- Gate: G-004 (only on failure)
- Relevant decisions/claims: D-004, C-009, C-010, C-011, C-030, C-032
- Lessons applied: L-20261028T215000Z-vst3-validator-not-in-local-suite, L-20261009T092005Z-assumed-visual-studio-2022-log-said-18, L-20261009T161500Z-work-and-build-directories-vanished-between-turns
- Exclusive resources: none

### S-005 Value entry (RKM and SI)
- Tier: T3
- Profile: software
- Depends on: S-003
- Inputs: plan/DECISIONS.md D-005; tests/fixtures/values_expected.json
- Actions:
  1. Implement `PedalDesigner.Core.Values.Parse(string text, Units expected)` exactly as D-005 states, falling back to `Quantity.Parse` for SI forms; refuse non-finite and negative R, C, L values.
  2. Create the subcommand `pd value parse` and wire the parser into the server's `values.check` before its existing check (record the edit in docs/UPSTREAM_CHANGES.md).
  3. Add a Help dialog line in `SpiceForgeWebUI/src/help.ts` ("Values: 4k7, 2M2, 4R7, 100n and 4.7k are all accepted") and the same in DesignDocs/UISpec.md (Properties panel).
- Outputs: PedalDesigner.Core/Values.cs; server edit; help.ts; UISpec.md
- Evidence produced: T-001, T-002, T-003, T-050
- Done when: CI green for T-001, T-002, T-003, T-050.
- Checkpoint: EXECUTION_LOG.md row
- On failure: a disagreement between the implementation and values_expected.json is investigated against D-005's text; the expected file is never regenerated by the implementer.
- Gate: none
- Relevant decisions/claims: D-005, C-008
- Lessons applied: L-20261009T234102Z-draft-test-unsatisfiable-found-by-oracle-t-021
- Exclusive resources: none

### S-006 Qualified control names
- Tier: T2
- Profile: software
- Depends on: S-003
- Inputs: plan/DECISIONS.md D-006 (Control naming); SpiceForge DynamicPots.cs, DynamicSwitches.cs, CircuitLoader.cs, SchematicProcessor.cs, SpiceForgePlugin.cs
- Actions:
  1. `grep -rn "nameOrGroup\|Matches(\|\.Group\|prefix +" SpiceForge SpiceForgeServer SpiceForgePlugin` and list every hit in docs/UPSTREAM_CHANGES.md before changing anything (lesson L-20261210T194700Z).
  2. Name every control inside a subcircuit `<instance path>/<name>`, qualify groups per instance, match on the full name only, in all the hits.
  3. Saved positions written by upstream SpiceForge with bare names for nested controls: on load, a bare name that matches exactly one qualified control is applied to it; one that matches several is ignored and reported in the server log (no silent ganging).
- Outputs: edits listed in docs/UPSTREAM_CHANGES.md
- Evidence produced: T-004, T-005
- Done when: CI green for T-004, T-005, and T-006, T-010, T-011 still green.
- Checkpoint: EXECUTION_LOG.md row
- On failure: if SpiceForge's own validation check regresses, fix before continuing. That check runs as a Linux-only ci.yml step added in this step: `dotnet run -c Release --project SpiceForge.Validate -- dynamic` (its exit status fails the job). S-002's ci.yml step 12a runs this exact command on the S-002 head, whose SpiceForge sources equal the S-001 import (S-002 Done-when), and records the failing cases and duration in EXECUTION_LOG.md as the baseline, and the implementer commits the failing case names to `ci/validate_baseline.txt`. The blocking step runs after pytest with `if: always()` and `--jobs auto` as `scripts/validate_check.sh`, which parses Validate's per-circuit output and fails only on a failing case not listed in `ci/validate_baseline.txt` (shown failing once on a deliberately broken circuit, logged in docs/ci/) (AA-30, PM6-03).
- Gate: none
- Relevant decisions/claims: D-006, C-007, C-028
- Lessons applied: L-20261210T194700Z-control-matching-rules-not-traced
- Exclusive resources: none

### S-007 Pre-flight checks
- Tier: T2
- Profile: software
- Depends on: S-005, S-006
- Inputs: plan/DECISIONS.md D-007; SpiceForgeServer/Documents/CircuitChecker.cs
- Actions:
  1. Implement `PedalDesigner.Core.Preflight.Run(document)` returning errors and warnings with the D-007 codes; it calls CircuitChecker for the existing checks, `values.check` on every component property (INVALID_VALUE), a graph search for NO_DC_PATH and SHORTED_SOURCE, and the analysis' initial conditions for BJT_CUTOFF and DC_NOT_CONVERGED.
  2. Expose it as `pd preflight` and server op `preflight.run`.
- Outputs: PedalDesigner.Core/Preflight.cs; server op
- Evidence produced: T-012 to T-019, T-043, T-044, T-051
- Done when: CI green for T-012, T-013 to T-017, T-018, T-019, T-043, T-044, T-051.
- Checkpoint: EXECUTION_LOG.md row
- On failure: a pre-flight error on a working circuit follows the false-positive decision rule; a fixture that does not show its fault (for example R9 not connecting as traced) is a TEST_CHALLENGE.md, not an edit.
- Gate: none
- Relevant decisions/claims: D-007, C-020, C-035
- Lessons applied: L-20261009T234120Z-readme-claims-not-tied-to-a-test-or-to-the-segmentation-condition
- Exclusive resources: none

### S-008 Blocks
- Tier: T2
- Profile: software
- Depends on: S-007
- Inputs: plan/DECISIONS.md D-006
- Actions:
  1. Implement capture (`PedalDesigner.Core.Blocks.Capture`): copy selected symbols and inner wires, create Ports at boundary connections named P1..Pn by (y, x), refuse Input/Speaker/Port in the selection, write `<out>/<Name>.schx`; with `--replace-out`, write the parent with one embedded `Circuit` instance wired to the same nodes.
  2. `pd block capture`, server ops `blocks.capture` and `blocks.list` (library folder default: the `blocks` folder inside the settings folder that SpiceForgeServer's `SettingsStore` (SpiceForgeServer/SettingsStore.cs) uses, overridable by the `library` argument; record the resolved path in docs/UPSTREAM_CHANGES.md).
- Outputs: PedalDesigner.Core/Blocks.cs; server ops
- Evidence produced: T-040, T-041, T-042, T-045, T-052
- Done when: CI green for T-040, T-041, T-042, T-045, T-052.
- Checkpoint: EXECUTION_LOG.md row
- On failure: if the replaced schematic renders differently by more than -120 dB, compare the node lists of both with `server-op circuit.check` and fix the wiring.
- Gate: none
- Relevant decisions/claims: D-006, C-007, C-029
- Lessons applied: none beyond those in S-006
- Exclusive resources: none

### S-009 C++ emitter and runtime
- Tier: T1
- Profile: software
- Depends on: S-004, S-006
- Inputs: plan/DECISIONS.md D-003, D-008; SpiceForge CompiledCircuit.cs, CircuitInterpreter.cs, LinearPortReduction.cs, ExpressionEvaluator.cs, Oversampler.cs, SchematicProcessor.cs
- Actions:
  0. Add the ci.yml xUnit step and `scripts/check_xunit.py`, `ci/required_xunit.txt` (D-016 xUnit), shown failing once on a TRX with no tests.
  0a. Before any emitter work, render each T-032 fixture with `pd render` at its export-time control positions and at the static T-032 values and compare the DC operating points; log the comparison in EXECUTION_LOG.md, and a difference above 1 mV at any node is a TEST_CHALLENGE to the planner (D-018; AA-37).
  0z. Create `PedalDesigner.Export/PedalDesigner.Export.csproj` (class library, net10.0, referencing PedalDesigner.Core, with `Template/**` as `EmbeddedResource`) and the non-frozen test project `PedalDesigner.Export.Tests` (xUnit, run by `dotnet test` in a ci.yml step added here); add both to `SpiceForge.slnx`; reference PedalDesigner.Export from PedalDesigner.Cli.
  1. List, for every live array the step lambda reads, the routine that writes it at run time (lesson L-20261210T194600Z) in `docs/export/ENGINE_INVENTORY.md`.
  1a. Add the instance property `StepLambda` to `CompiledCircuit` (D-003, PM-03) and read the tree only from it; add to PedalDesigner.Export.Tests an xUnit test that emits two different circuits concurrently 50 times and checks each Engine.cpp is byte-equal to its single-threaded emission.
  1b. Emit one engine class per rate in {44100, 48000, 88200, 96000} (D-003 Sample rates); the harness and bench take `--rate`.
  2. Implement `CppEmitter` (ExpressionVisitor) for the node and call inventory in D-003, refusing anything else with exit 4; emit `Engine.hpp/.cpp` for both lambdas and the array data; format every number through one function that writes a round-trippable literal (`R` format, `std::numeric_limits` for infinities; lesson L-20261009T120007Z).
  3. Port `SolveLinearStep`, `LinearPortReduction.Update` and helpers, the step driver, `LinearOversampler` and the control layer to `pd_runtime.hpp`; each ported routine carries a comment naming its C# source file and line range at 73b0f3f.
  4. The project writer copies `PedalDesigner.Export/Template/` (embedded as resources of PedalDesigner.Export) into `--out` and fills in: `Plugin.hpp` with `constexpr int kNumParams = n;`, `Plugin.cpp` declaring each parameter with its name as a JSON-escaped C++ literal, `config.h`, `CMakeLists.txt`, `NOTICE.txt`, `export.json`, `src/pd_plugin_dsp.hpp` (D-003 "Plug-in audio path"; the harness and the plug-in both call it), `harness/pd_engine_render.cpp` and `harness/pd_engine_bench.cpp` (Interfaces; in S-009 the bench file is a compilable stub printing `{"error":"bench not built"}`, completed in S-011, so no S-009 test depends on it). S-010 adds the editor layout and the build command; it does not change which files exist.
  4a. Write `tools/ci/msvc_env.sh`: find Visual Studio with `"/c/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe" -latest -property installationPath`, run `cmd //c "call \"<path>\\VC\\Auxiliary\\Build\\vcvars64.bat\" >nul && set"`, write `INCLUDE`, `LIB` and `LIBPATH` to `$GITHUB_ENV`, and the PATH entries that contain `Microsoft Visual Studio` or `Windows Kits` to `$GITHUB_PATH` (PATH itself is never overwritten); add a Windows-only ci.yml step before pytest that runs it and writes `CXX=cl` to `$GITHUB_ENV`; Linux sets `CXX=g++`.
  5. Validate `--name` and `--out` as D-008 states before writing anything.
  6. Expose `pd export emit` and server op `export.emit`.
- Outputs: PedalDesigner.Export/ (emitter, runtime, templates); docs/export/ENGINE_INVENTORY.md; tools/ci/msvc_env.sh; ci.yml step
- Evidence produced: T-020, T-021, T-022, T-023, T-026, T-027, T-028, T-029, T-032, T-033, T-053
- Done when: CI green for T-020, T-021, T-022, T-023, T-026, T-027, T-028, T-029, T-032, T-033, T-053 on both runners, and the concurrency xUnit test is listed in `ci/required_xunit.txt` and reported passed by `check_xunit.py` on both runners (D-016 xUnit); record each CI job's duration in EXECUTION_LOG.md (four engines per emit; PM2-14). On Linux the tests compile with `CXX=g++`. On Windows the job runs `tools/ci/msvc_env.sh` first and sets `CXX=cl` (action 4a; knowledge item K-20261009T092107Z: cl.exe needs the vcvars environment).
- Checkpoint: EXECUTION_LOG.md row
- On failure: T-022 misses: decision rule in plan/DECISIONS.md. An untranslatable node: decision rule (add a translation plus a non-frozen unit test).
- Gate: G-005 only through the decision rule
- Relevant decisions/claims: D-003, D-004, D-008, C-005, C-017, C-031
- Lessons applied: L-20261210T194600Z-engine-scope-read-from-one-file, L-20261009T120007Z-emitted-float-literals-invalid-or-subnormal, L-20261007T150800Z-host-facing-accessors-missing, L-20261009T161100Z-audio-thread-takes-mutex-and-copies-vectors-not-in-premortem
- Exclusive resources: none

### S-010 Export build to VST3
- Tier: T2
- Profile: software
- Depends on: S-004, S-009, S-011 (the pre-flight bench warnings of action 4 use S-011's bench; AA-39)
- Inputs: PedalDesigner.Export/Template from S-004; plan/DECISIONS.md D-004, D-008
- Actions:
  1. Turn the S-004 template into the generated project: one IVKnobControl per pot and one IVSwitchControl (2 positions) or IVTabSwitchControl (more) per switch, labels from the manifest, at most 6 per row; parameters static with ids 0..n-1; `OnReset` calls `PdDsp::reset(rate, <current host values>)`, which selects the engine for the host's rate, resets it to that rate's export-time DC state and re-applies the host values, then `startFade()` (D-003, D-017, PM6-01); the audio callback allocates nothing and takes no lock (parameter changes go through iPlug2's parameter values read at block start).
  2. Plug-in ID, codes, channel I/O and target name as D-008 states; the audio path as D-003 "Plug-in audio path" states (reset to the export-time DC state with a 200 ms fade-in, no settling (D-017), FTZ/DAZ, non-finite recovery, unsupported-rate pass-through with the editor label).
  2a. Add to `tests_extra/` (D-016): a test that drives sp3t through host-normalised values (0, 0.5, 1) via pd_plugin_dsp.hpp and checks positions 0, 1, 2; a check that the generated CMakeLists.txt sets `-ffp-contract=off` (GCC/Clang) and `/fp:precise` (MSVC) and no `-march`/`/arch:AVX2`; a test that sets parameters from a second thread 1,000 times while processing, built with `-fsanitize=thread` on Linux (run under `setarch -R`); a test that sets non-default parameters, processes 0.5 s, resets at the same rate and then at another rate, and then asserts through `PdDsp::debugState()` that `ParameterValues` and the ramp targets equal the conversion of the current host values (not the export-time ones), and that after the fade the output matches an instance constructed directly with those values (no reset) to -100 dB; the test is shown failing once with the value write-back removed from `reset`, logged in docs/ci/ (PM5-01, AA-54, PM6-01); a test, on the fuzz_face and blues_breaker exports, that runs two engine instances with different parameters, interleaved block by block and then concurrently on two threads under TSan, each bit-identical to its own single-instance render, and asserts that every array ENGINE_INVENTORY.md marks as written for that circuit is written during the test, using per-array write counters compiled with `PD_TESTING` (the inventory is per circuit; arrays on code paths the circuit does not take are listed as such and logged; PM4-01, PM5-04, PM6-06); a test that exports a design with 40- and 100-character nested control names, and rc2 (no controls), builds both and runs pluginval, on both runners (PM4-02, PM5-16); a test, through pd_plugin_dsp.hpp with ASan, that resets at 44.1 kHz then 48 kHz and processes, asserting finite output and the fade-in (D-017); a test that feeds L = R through `pd_engine_render --stereo-dup` and matches the mono render to -100 dB (PM3-03); a test that runs `export build` twice with `PD_CACHE_DIR` and no `--iplug2` and asserts the second run fetches nothing (PM3-04); a test that kills only the `pd` process (not its process tree) during the fetch and checks the next run succeeds, on both runners (PM3-11, PM5-07); a fixture whose pot is named `Bass & Mid+'s` exported and compiled, and a control name with a newline refused (PM3-08, PM3-S1); on Windows, a test that runs `export build` with INCLUDE, LIB, LIBPATH unset and Visual Studio entries removed from PATH (PM2-12); a test that `--replace-out` onto an existing file is refused (PM2-20); a test that builds `pd_engine_bench` with a global `operator new` counter and asserts zero allocations after warm-up across the pot sweep, a 10 s silence tail and `PdDsp::reset` calls at two rates (AA-22); a test that injects NaN into the harness input and expects exit 6 with `recoveries >= 1`, and checks that the written output is finite again within one block (audit pass 3); a test that pre-creates a partial iPlug2 cache folder and asserts `export build` repairs it.
  3. `pd export build <dir> [--iplug2 <path>]`: detect the toolchain as D-008 "Toolchain detection" states before anything else and exit 5 listing the missing ones; add an xUnit test of the Windows generator choice over recorded `vswhere` and `cmake --help` outputs for Visual Studio 17 and 18, listed in `ci/required_xunit.txt`; log the MSVC version (`cl` banner) in EXECUTION_LOG.md with each Windows result (PM4-13); otherwise configure and build the VST3 target (CMake project name `<Target>-<code>`) with the generator D-008 "Toolchain detection" chooses (`-G Ninja -DCMAKE_BUILD_TYPE=Release` on Linux; on Windows Ninja inside the vcvars environment, or the Visual Studio generator for the found version with `-A x64` and `--config Release`) in `<dir>/build`, find the bundle by a recursive search of `<dir>/build` for `<Target>-<code>.vst3` containing the asserted binary, and print `{"vst3": <path>}`. Without `--iplug2` it runs the logic of `tools/ci/fetch_iplug2.sh` with the cache in `$HOME/.cache/pedal-designer` (Linux) or `%LOCALAPPDATA%\pedal-designer\cache` (Windows).
  4. Server op `export.build` (registry check, asynchronous with progress events; D-008) and the editor's progress display; the `OVER_BUDGET` warning (D-008 Cost warning) and a `NEWTON_CAPPED` pre-flight warning when, in the pre-flight bench's measured second, `CompiledCircuit.CappedSteps` exceeds 0.1 % of steps (AA-39), with a tests_extra test where the Fuzz Face warns and the TS-9 does not (PM4-08).
- Outputs: PedalDesigner.Export/Template/ (final); CLI and server additions
- Evidence produced: T-024, T-025; tests_extra tests of action 2a
- Done when: CI green for T-024 and T-025 on both runners, and every action 2a tests_extra testcase is listed in `ci/required_extra.txt` with its runner (`any`, or `ubuntu-24.04` for the sanitizer test, `windows-2022` for the vcvars test) and passes there (D-016 "Required tests_extra").
- Checkpoint: EXECUTION_LOG.md row
- On failure: pluginval failures follow the decision rule (fix, never lower strictness).
- Gate: none
- Relevant decisions/claims: D-004, D-008, C-027, C-030, C-032
- Lessons applied: L-20261101T140000Z-intermittent-host-failure-needs-a-stress-test, L-20261009T161100Z-audio-thread-takes-mutex-and-copies-vectors-not-in-premortem, L-20261015T090000Z-public-repo-artifacts-are-publication
- Exclusive resources: none

### S-011 Benchmarks and real-time budgets
- Tier: T3
- Profile: software
- Depends on: S-009
- Inputs: tests/test_perf.py; plan/DECISIONS.md Interfaces (`bench`)
- Actions:
  1. Implement `pd bench` for the C# engine (SchematicProcessor at 128-sample blocks, Stopwatch around each block, `--pot-sweep` moving every pot with a 0.5 Hz triangle) and for the exported engine (`--engine cpp --export-dir <dir>`: compile `<dir>/harness/pd_engine_bench.cpp` with `<dir>/src/Engine.cpp` using the compiler in `CXX`, else `g++` then `cl` on PATH, flags `-std=c++17 -O2 -ffp-contract=off` or `/std:c++17 /O2 /fp:precise /EHsc`; the bench program times each 128-sample block with `std::chrono::steady_clock`, applies the same pot sweep, and prints the JSON of Interfaces, which `pd bench` relays).
  1a. The figures for `docs/perf/BASELINE.md` come from the T-030/T-031 assertion values the CI job writes to `$GITHUB_STEP_SUMMARY` and to a `::notice title=bench::` annotation (added to ci.yml in this step: a dedicated step placed after the S-009 `msvc_env.sh` step and before pytest runs `dotnet artifacts/pd/pd.dll export emit tests/fixtures/circuits/fuzz_face.schx --out "$RUNNER_TEMP/ff" --name FuzzFace`, then `pd bench tests/fixtures/circuits/fuzz_face.schx --seconds 10 --block 128 --pot-sweep` and the same with `--engine cpp --export-dir "$RUNNER_TEMP/ff"`, printing both JSON results).
  2. Write `scripts/write_baseline.py`, which writes `docs/perf/BASELINE.md` from the bench JSON annotations of a run (head SHA, run attempt, runner, figures), and run it on the first green run; figures are never typed by hand (PM-26). Add an informational ci.yml step that benches LiveSPICE's `Big Muff Pi` example (copied to `tools/bench/big_muff.schx` with attribution) and prints its figures with no threshold (PM-15).
- Outputs: CLI bench; docs/perf/BASELINE.md
- Evidence produced: T-030, T-031
- Done when: CI green for T-030 and T-031 on both runners, or the decision rule has halted at G-005.
- Checkpoint: EXECUTION_LOG.md row with figures
- On failure: decision rule (optimise once, then G-005).
- Gate: G-005 only through the decision rule
- Relevant decisions/claims: A-016, C-018
- Lessons applied: L-20261101T041800Z-perf-harness-must-exercise-what-it-reports, L-20261009T150301Z-zoom-cost-was-measured-with-inter-raf-deltas-which-headless-
- Exclusive resources: CI runner (benchmarks run alone in their job step)

### S-012 Editor user interface
- Tier: T3
- Profile: software
- Depends on: S-005, S-007, S-008, S-010
- Inputs: SpiceForgeWebUI; DesignDocs/UISpec.md; tests/test_ui_smoke.py (data-testid values); plan/DECISIONS.md D-003 (preview settings)
- Actions:
  1. Add `data-testid` attributes: `open-file-input` (the hidden file input used by Open), `schematic-canvas`, `symbol-<ComponentName>` on each symbol's group, `property-<PropertyName>` on each properties-panel field.
  2. Pre-flight: a toolbar button `preflight-run` and a panel `preflight-panel` listing each problem with its code and message; clicking a problem selects its elements.
  3. Blocks: a toolbar button `block-capture` enabled when the selection is capturable, opening a dialog for the block name and port names; a "My Blocks" section in the component library listing `blocks.list`.
  4. Export: a toolbar button `export-open` opening a dialog with `export-name`, an output folder chooser and a Build button; it shows the `toolchain-missing` list in plain words when the build exits 5; it passes the running simulation's id as `sim`, shows "Preview runs at <settings>; the export uses 8x, linear, cap 8" and keeps Build disabled until the user confirms when they differ (D-003); add a tests_extra Playwright test that configures the simulation to 4x/sinc, opens the dialog and asserts the warning and the disabled Build, listed in `ci/required_extra.txt`.
  5. Update DesignDocs/UISpec.md and `SpiceForgeWebUI/src/help.ts` for every new control (SpiceForge AGENTS.md conventions).
- Outputs: SpiceForgeWebUI/src changes; UISpec.md; help.ts
- Evidence produced: T-060, T-061, T-062
- Done when: CI green for T-060, T-061, T-062 on both runners.
- Checkpoint: EXECUTION_LOG.md row
- On failure: a Chromium download failure on a runner follows the dotnet-restore rule (retry once, then BLOCKED.md).
- Gate: none
- Relevant decisions/claims: D-005 to D-008
- Lessons applied: L-20261128T175500Z-page-wiring-untested-below-pure-helpers, L-20261009T160200Z-ui-compiled-but-never-run-and-smoke-test-abandoned
- Exclusive resources: none

### S-013 Documentation
- Tier: T3
- Profile: software
- Depends on: S-012
- Inputs: README.md; plan/DECISIONS.md
- Actions:
  1. README: how to build, run the editor, enter values, run pre-flight, capture blocks, export a VST3 (with the toolchain needed on each platform) and the version-1 limitations (including that My Blocks' promoted controls cannot be renamed or hidden; D-018). Each behaviour sentence names the test that shows it (lesson L-20261009T234120Z).
  2. `docs/LICENSES.md`: the licences of everything an exported plug-in contains (D-010).
- Outputs: README.md; docs/LICENSES.md
- Evidence produced: none
- Done when: `test "$(grep -c 'T-0' README.md)" -ge 8`; `grep -q iPlug2 docs/LICENSES.md && grep -q 'VST3 SDK' docs/LICENSES.md && grep -q SpiceForge docs/LICENSES.md`.
- Checkpoint: EXECUTION_LOG.md row
- On failure: n/a
- Gate: none
- Relevant decisions/claims: D-010
- Lessons applied: L-20261009T234120Z-readme-claims-not-tied-to-a-test-or-to-the-segmentation-condition, L-20261102T232000Z-american-conventions-and-us-sources-for-british-english-user
- Exclusive resources: none

### S-REVIEW Code review
- Tier: T2 (fresh context; authored none of the code)
- Profile: software
- Depends on: S-011, S-013
- Inputs: `git diff 73b0f3f04f512b176db4f7f6ab7d9587c00e26bd..HEAD -- . ':!tests' ':!research' ':!lessons' ':!knowledge'` (the fork's own changes, which include every upstream edit listed in docs/UPSTREAM_CHANGES.md); the new projects PedalDesigner.Core, PedalDesigner.Cli, PedalDesigner.Export; tests/
- Actions:
  1. Review the full diff for bad code and anti-patterns, untested code paths (each mapped to a frozen test or named as a gap), security issues (XML parsing, paths, process launching in `export build`, the server's token and origin checks unchanged) and dependency currency (a ci.yml job `deps` on ubuntu-24.04 added in this step, with the checkout (submodules recursive), setup-dotnet and setup-node steps and pins of S-002, then, each `run:` starting `set -euo pipefail`: `mkdir -p artifacts`; `dotnet restore SpiceForge.slnx`; `dotnet list SpiceForge.slnx package --outdated | tee artifacts/outdated.txt`; `dotnet list SpiceForge.slnx package --vulnerable --include-transitive | tee artifacts/vulnerable.txt; if grep -Eq 'High|Critical' artifacts/vulnerable.txt; then exit 1; fi`; `cd SpiceForgeWebUI && rc=0; npm outdated | tee ../artifacts/npm-outdated.txt || rc=$?; if [ "$rc" -gt 1 ]; then exit "$rc"; fi` (npm outdated exits 1 when something is outdated, which is information, not failure); the review quotes the three files).
  2. Classify findings by Global Rule 4; fix Critical and High before any later step; record every fix of the implementer's own mistake as a lesson in the same commit (skill plan-record-integrity rule 5).
- Outputs: reviews/CODE_REVIEW.md (each finding linked to its fix commit or an R-### entry)
- Evidence produced: none
- Done when: reviews/CODE_REVIEW.md exists, lists every finding with severity and status, and has no open Critical or High finding; every tests_extra testcase it added is listed in `ci/required_extra.txt` and passes on its runner (PM5-02); on the head SHA every frozen test except T-070 (owned by S-LISTEN) and any accepted at G-005 is in the `passed` annotations of both runs.
- Checkpoint: EXECUTION_LOG.md row
- On failure: a reviewer that cannot run (429, no output): retry once after the reset, then a disclosed separated pass by the implementer, recorded as a tier substitution (lesson L-20261119T150000Z).
- Gate: none
- Relevant decisions/claims: all D-###
- Lessons applied: L-20261119T150000Z-review-agents-assumed-available
- Exclusive resources: none

### S-ADVERSARIAL Adversarial review
- Tier: T2 or T1 (fresh context)
- Profile: software
- Depends on: S-REVIEW
- Inputs: the implementation branch; plan/ASSUMPTIONS.md
- Actions:
  1. Try to break: hostile and malformed `.schx` and block files (huge, deeply nested, wrong encodings, external entities), value strings (Unicode lookalikes, very long, exponent overflow), export names and paths (Windows reserved names `CON`, `NUL`; trailing dots; long paths), a circuit whose emitted code is enormous, missing or broken toolchains, an interrupted export build, pot automation at every block size, NaN and infinite parameter values at the plug-in boundary.
  2. Every confirmed break becomes a test in `tests_extra/` (unfrozen, run by CI) plus an AMENDMENT_REQUEST.md asking the planner to freeze it (D-016; a request to freeze new tests does not halt: halting applies only to changes to existing frozen tests), or an accepted R-### with severity; Critical and High breaks block S-INTEGRATE.
- Outputs: reviews/ADVERSARIAL_REVIEW.md
- Evidence produced: new tests if any
- Done when: reviews/ADVERSARIAL_REVIEW.md lists every attempt with its outcome and has no open Critical or High break, and every tests_extra testcase it added is listed in `ci/required_extra.txt` and passes on its runner.
- Checkpoint: EXECUTION_LOG.md row
- On failure: as S-REVIEW.
- Gate: none
- Relevant decisions/claims: A-017
- Lessons applied: L-20261101T140000Z-intermittent-host-failure-needs-a-stress-test
- Exclusive resources: none

### S-LISTEN Listening validation
- Tier: T3
- Profile: software (audio)
- Depends on: S-ADVERSARIAL
- Inputs: plan/DECISIONS.md D-015; plan/GATES.md G-LISTEN; skill scripts copied from qualitycoding/skills @43f439531341b8a2f1168d195572d4a8961d4dff `skills/audio-blind-listening-validation/scripts/make_blind_pairs.py` and `score_blind.py` (Apache-2.0; copied with their licence header into `tools/listen/`)
- Actions:
  0a. Install `soundfile==0.14.0` (the skill's scripts read and write WAV with it, and the listening scripts write 24-bit WAV with it; version looked up in SP04, [research/spikes/sp04-bundle-check/pins.out](https://github.com/qualitycoding/pedal-designer/tree/gen-20261210T175941Z-pedal-designer/research/spikes/sp04-bundle-check/pins.out)) with `python -m pip install soundfile==0.14.0`, as a step of listen-evidence.yml after ci.yml step 7, in `build_all.sh` before anything else, and in the ci.yml step that fetches the evidence branch; `tests/requirements.txt` is frozen and stays unchanged.
  0. Write the scripts this step runs (`tools/listen/make_di.py`, `make_listen_refs.py`, `make_listen_cands.py`, `render_demos.py`, `build_all.sh` which runs actions 1 to 6, runs T-070 against `build/listen/` and exports `LISTEN_BUNDLE` and `LISTEN_SOURCES`) and the workflow `.github/workflows/listen-evidence.yml` (trigger: `push` to `impl-20261210T175941Z-pedal-designer` with `if: contains(github.event.head_commit.message, '[gate-evidence G-LISTEN]')`; `runs-on: ubuntu-24.04`; two jobs (PM-19): `build` with `permissions: {contents: read}` runs the build and uploads the evidence folder as an artifact, and `publish` with `permissions: {contents: write}` downloads it and only commits and pushes (it installs nothing); `concurrency: evidence-G-LISTEN`; `defaults: run: shell: bash`, every run starting `set -euo pipefail`; steps as ci.yml steps 1 to 7 plus `tools/listen/build_all.sh` and pushes to the two orphan branches of D-018 (listener blindness): `evidence/G-LISTEN` with `bundle/` minus `key.json.b64` and `sources.json.b64`, `SHEET.md`, `demos/`, `SHA256SUMS` and `ATTRIBUTION.md`, and `evidence/G-LISTEN-key` with `key.json.b64`, `sources.json.b64`, `ref/` and `cand/`; the workflow fetches each branch if it exists, replaces its tree in its own `git worktree` with the set from `build/listen/` (so `.gitignore`'s `build/` does not apply), commits on top and pushes without force; each gate record cites the evidence commit SHA and URLs at that SHA (PM6-07)). Add a ci.yml step before pytest that, when `git ls-remote origin` finds both evidence branches, fetches `evidence/G-LISTEN` into `build/listen` and `evidence/G-LISTEN-key` over it (key files into `build/listen/bundle`) and writes `LISTEN_BUNDLE=$PWD/build/listen/bundle`, `LISTEN_SOURCES=$PWD/build/listen/ref` and `LISTEN_CANDIDATES=$PWD/build/listen/cand` to `$GITHUB_ENV` (on Windows through `cygpath -m`).
  1. `tools/listen/make_di.py --seed 20261210 --out build/listen/di`: six 4 s mono 48 kHz float64 DI phrases (low E chug, open chord strum, single-note melody, palm-muted riff, slow arpeggio, high lead line) from a Karplus-Strong model, peak 0.5.
  2. References: `tools/listen/make_listen_refs.py` runs make_refs.py's method (ngspice, PWL, LinearOversampler operator) for clipper and rc2 on each phrase: 12 files `build/listen/ref/<circuit>-<phrase>.wav` (24-bit, 48 kHz). Candidates: `tools/listen/make_listen_cands.py` (written in action 0) runs `pd export emit` for clipper and rc2, compiles each `pd_engine_render` with the S-009 flags, renders each DI phrase (float64 in, float64 out) and writes `build/listen/cand/<circuit>-<phrase>.wav` (24-bit, 48 kHz).
  3. Before building pairs, compute per stem the rms error of candidate against reference and require <= -80 dB; add to METRICS.md, for each demo, the fraction of Newton-capped steps (`--report-capped`; PM4-08) (the frozen threshold of T-023); record the table in `build/listen/METRICS.md`. A stem above -80 dB halts at G-005 with the table (it is the same failure T-023 checks, on other input).
  4. Pairs: `python tools/listen/make_blind_pairs.py --ref build/listen/ref --cand build/listen/cand --out build/listen/bundle --seed <seed> --fs 48000 --window start` (these flags ran in planning spike SP04) with seed 1 in round 1 and a new seed every round; write `build/listen/bundle/SHEET.md` (instructions and blank answer lines A/B, no key).
  5. Run T-070 with `LISTEN_BUNDLE=build/listen/bundle LISTEN_SOURCES=build/listen/ref LISTEN_CANDIDATES=build/listen/cand`; it must pass before anything is delivered.
  6. Demos: event files `tools/listen/demos/*.txt`, one event per line: `phrase <name>`, `circuit <ts9|fuzz_face>`, `jump <param-id> <value> <seconds>`, `sweep <param-id> <from> <to> <start-seconds> <duration-seconds>` (rendered as `--param-at` points every 10 ms along the line); rendered by `render_demos.py` rendered headlessly through the exported TS-9 and Fuzz Face engines with the plug-in's 5 ms pot ramp (`--ramp-ms 5`) and without `--fade` (D-003; AA-51) into `demo-NN-<topic>.wav`: each phrase through each pedal; each pot swept 0 to 1 over 4 s; TS-9 with its first pot jumped at 2 s.
  7. Evidence: commit with message containing `[gate-evidence G-LISTEN]`; a CI job (own concurrency group `evidence-G-LISTEN`) builds the bundle and demos and pushes them with `SHA256SUMS` and `ATTRIBUTION.md` to the orphan branch `evidence/G-LISTEN`. All material is project-made and redistributable. The branch holds only the pairs, SHEET.md and demos; the key, sources, `ref/` and `cand/` follow D-018 (listener blindness; AA-41). The publish job declares `permissions: contents: write`; if its push is refused, the implementer writes BLOCKED.md quoting the push error and naming the likely causes: a branch protection rule or ruleset on `evidence/*`, an organisation policy restricting the token, or a non-fast-forward push (AA-14, PM6-07).
  8. Open GATE-G-LISTEN-r<N>.md with the zip URL `https://github.com/qualitycoding/pedal-designer/archive/<evidence commit SHA>.zip` (PM6-07) and per-file raw URLs, METRICS.md, and the questions in plan/GATES.md.
  9. After the response, score with `python tools/listen/score_blind.py --key <key.json.b64 fetched from evidence/G-LISTEN-key> --answers <letters>` and record seed, score, p-value and the verbatim remarks in the gate record.
- Outputs: tools/listen/; GATE-G-LISTEN-r<N>.md; branch evidence/G-LISTEN
- Evidence produced: T-070
- Done when: T-070 passes on the bundle; GATE-G-LISTEN-r<N>.md has Status ANSWERED with response `proceed`, `proceed-without-build` or `proceed-with-rescope: <text>`, and the score meets the frozen pass condition (at most 8 of 12 correct) or the response explicitly accepts it.
- Checkpoint: EXECUTION_LOG.md row; gate record committed
- On failure: `iterate: <notes>` runs the skill's iterate procedure (at most 3 rounds, new seed each round; changes must be explained by a general mechanism); after round 3 escalate per G-LISTEN.
- Gate: G-LISTEN
- Relevant decisions/claims: D-011, D-015, C-013
- Lessons applied: L-20261106T010000Z-verify-blind-references-against-sources, L-20261106T180200Z-reference-fit-before-listening, L-20261106T180100Z-frozen-metric-caps-the-property-under-listening, L-20261106T180300Z-twelve-pairs-too-noisy-to-steer-iteration, L-20261007T151000Z-large-evidence-off-impl-branch, L-20261106T180400Z-scan-for-leaks-must-skip-audio-payload
- Exclusive resources: none

### S-INTEGRATE Integration (route pull-request)
- Tier: T4
- Profile: software
- Depends on: S-LISTEN
- Inputs: plan/DECISIONS.md D-014
- Actions:
  1. `git fetch origin main`; if `main` moved since `0b58437dc1206c01f6c13b3b3f5d307658a3affd`, merge it into `impl-20261210T175941Z-pedal-designer`, re-run the frozen suite and `sha256sum -c tests/FROZEN_MANIFEST.sha256`; a conflict in a frozen file is a TEST_CHALLENGE.md.
  2. Tag the current head `pre-integrate-20261210T175941Z` and push the tag. Then remove from the branch what stays off `main` per D-014: `git rm -r --cached --ignore-unmatch research premortem .checkpoints lessons knowledge retro scripts/cold_read_check.py scripts/check_register.py` in a commit titled "Keep planning records off main (D-014)" (the files stay in the tag and on the generation branch).
  2a. On the branch, rewrite links in HANDOFF.md and plan/ that point into `research/`, `premortem/`, `lessons/` or `knowledge/` to point at the generation branch on GitHub (`https://github.com/qualitycoding/pedal-designer/tree/gen-20261210T175941Z-pedal-designer/<path>`), since those folders do not travel to `main` (PM-21).
  3. Open a pull request from `impl-20261210T175941Z-pedal-designer` to `main` whose description lists the steps completed, the gate records, DEVIATIONS.md, the review reports, links to both branches, and ends with the pull-request attribution line in HANDOFF.md. Wait for every check on its head commit.
- Outputs: pull request (its EXECUTION_LOG.md row is written on the retro branch in S-RETRO)
- Evidence produced: none
- Done when: the pull request exists, `ci/accepted_red.txt` holds only `gate:` entries, and every check on its head commit is green; each accepted testcase is listed in the pull request description. Fix commits are allowed until the checks are green; if, after the G-LISTEN evidence commit, re-emitting the demo and pair circuits at HEAD gives a different hash of the whole emitted project (sha256 over the sorted file list and contents, recorded at the evidence commit in METRICS.md) than at that commit, the evidence is rebuilt and G-LISTEN questions 2 to 5 are asked again before integration (PM5-13); after that no commit follows on this branch; the pull request URL is recorded in EXECUTION_LOG.md on the retro branch (S-RETRO). The implementer does not merge.
- Checkpoint: the tag and the pull request; nothing further is committed to this branch
- On failure: a red check is fixed on the branch; never force-push `main` or bypass checks.
- Gate: none
- Relevant decisions/claims: D-014, A-014
- Lessons applied: L-20261101T042000Z-commit-gate-records-with-the-response
- Exclusive resources: none

### S-RETRO Retrospective
- Tier: T2 (fresh context)
- Profile: software
- Depends on: S-INTEGRATE
- Inputs: EXECUTION_LOG.md, commits, DEVIATIONS.md, BLOCKED.md, TEST_CHALLENGE.md, GATE-*.md, CI history, [research/PRIOR_KNOWLEDGE.md](https://github.com/qualitycoding/pedal-designer/tree/gen-20261210T175941Z-pedal-designer/research/PRIOR_KNOWLEDGE.md), lessons/, knowledge/ (from the generation branch)
- Actions: create branch `retro-20261210T175941Z-pedal-designer` from tag `pre-integrate-20261210T175941Z` (it still holds lessons/ and knowledge/ from planning and implementation) and do all S-RETRO and S-KNOW commits there; record the pull request URL in its EXECUTION_LOG.md. Then protocol 3.7.1 as restated in HANDOFF.md: a T4 agent collects the inputs into `retro/DIGEST.md`; the T2 agent answers questions 1 to 6, including the "Protocol performance" table, and writes lessons, knowledge items and source-register additions.
- Outputs: RETROSPECTIVE.md; new lessons/ and knowledge/ files
- Evidence produced: none
- Done when: every finding links to an L- or K- file and `python scripts/check_knowledge_schema.py` exits 0.
- Checkpoint: EXECUTION_LOG.md row
- On failure: as S-REVIEW.
- Gate: none
- Relevant decisions/claims: none
- Lessons applied: L-20261004T102010Z-plan-controls-not-traced-to-delivery
- Exclusive resources: none

### S-KNOW Lessons and knowledge push
- Tier: T4
- Profile: software
- Depends on: S-RETRO
- Inputs: lessons/, knowledge/ on branch retro-20261210T175941Z-pedal-designer; A-015
- Actions: protocol 3.7.2 as restated in HANDOFF.md: halt at G-003; on sign-off copy lessons to qualitycoding/Lessons under `lessons/<primary-tag>/`, knowledge to qualitycoding/knowledge under `knowledge/<subject>/`, add new tags to each TAXONOMY.md, run each store's `python scripts/build_index.py` and `python scripts/check_knowledge_schema.py`, push; up to 3 retries per store, else `git bundle create`.
- Outputs: pushes to the two stores, or bundles
- Evidence produced: none
- Done when: both pushes succeeded and each index lists every pushed ID, or the response was `do-not-push`, or the bundle fallback was written and reported.
- Checkpoint: EXECUTION_LOG.md row
- On failure: bundle fallback.
- Gate: G-003
- Relevant decisions/claims: A-015
- Lessons applied: L-20261027T121000Z-wrong-knowledge-store
- Exclusive resources: none
