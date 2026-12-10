# Plan: Pedal Designer (fork of SpiceForge with RKM entry, pre-flight checks, blocks and per-design VST3 export)

<!-- STATUS HEADER: written in Phase 5 -->

Reading order: HANDOFF.md, then this file, then plan/DECISIONS.md (interfaces and decision rules), plan/GATES.md, plan/ENVIRONMENT.md, plan/TRACEABILITY.md.

Conventions used in every step:
- `$PD` means the published `pd` command: on Linux `dotnet artifacts/pd/pd.dll`, on Windows `dotnet artifacts/pd/pd.dll` as well (framework-dependent publish, D-009). It is produced by `dotnet publish PedalDesigner.Cli -c Release -o artifacts/pd`.
- "The frozen suite" means `python -m pytest tests -p no:cacheprovider --junitxml=artifacts/junit.xml` with `PD_CLI="$PD"`. A step's Done-when names the tests that must pass; other tests may still fail until their own step.
- "CI green for T-x" means: on the head commit of `impl-<run_id>`, the workflow `ci.yml` (created in S-002) shows those tests passed in its JUnit report on both `ubuntu-24.04` and `windows-2022`, read through api.github.com (`/repos/qualitycoding/pedal-designer/commits/<sha>/check-runs` and the uploaded `junit-<os>` artifact) or the Actions page; the result is quoted with the head SHA (skill ci-gate-must-be-able-to-fail rule 10).
- Every commit message ends with the attribution lines in HANDOFF.md. Commit and push after every step (Rule 6), then `git ls-remote origin refs/heads/impl-<run_id>` must equal `git rev-parse HEAD`.

### S-000 Environment and access verification
- Tier: T4
- Profile: software
- Depends on: none
- Inputs: plan/ENVIRONMENT.md; HANDOFF.md
- Actions:
  1. `git fetch origin gen-20261210T175941Z-pedal-designer && git checkout -b impl-20261210T175941Z-pedal-designer origin/gen-20261210T175941Z-pedal-designer` (the run id is `20261210T175941Z-pedal-designer`; the branch name is written out in full, so nothing is substituted).
  2. Run the Linux setup commands in plan/ENVIRONMENT.md "Setup commands"; record each command's exit status.
  3. Check access: `git push --dry-run origin HEAD:refs/heads/impl-20261210T175941Z-pedal-designer` exits 0; `curl -s -o /dev/null -w '%{http_code}' https://api.github.com/repos/qualitycoding/pedal-designer` prints 200; probe each host in plan/ENVIRONMENT.md "Hosts" with `curl -s -m 10 -o /dev/null -w '%{http_code}'` and write the results into EXECUTION_LOG.md, noting every difference from the planning record (lesson L-20261105T220500Z; skill plan-external-dependency-probe rule 6).
  4. Verify the freeze: `sha256sum -c tests/FROZEN_MANIFEST.sha256` exits 0.
  5. Create `EXECUTION_LOG.md` with the header `| UTC time | Step | Attempt | Outcome | Commit | Note |` and one row for this step, and `DEVIATIONS.md` with the header `# Deviations`.
- Outputs: EXECUTION_LOG.md, DEVIATIONS.md, branch impl-20261210T175941Z-pedal-designer on the remote
- Evidence produced: none
- Done when: steps 2 to 4 exit 0; EXECUTION_LOG.md exists with one row whose Outcome is `pass`; `git ls-remote origin refs/heads/impl-20261210T175941Z-pedal-designer` equals `git rev-parse HEAD`.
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
  2. `git merge --allow-unrelated-histories --no-ff -m "Import SpiceForge 73b0f3f as the base (D-002)" FETCH_HEAD`. Resolve the one expected conflict (`README.md`, which both sides have) by keeping SpiceForge's README text below a new first section titled "Pedal Designer" that says: what this fork adds (RKM entry, pre-flight checks, blocks, per-design VST3 export), that it is based on SpiceForge by Mike Oliphant (MIT) and LiveSPICE by Dillon Sharlet (MIT), and the version-1 limitations (no macOS; op-amp-at-rail and BJT-saturation warnings not implemented; no binary releases).
  3. `git submodule update --init --recursive` and record `git submodule status --recursive` in EXECUTION_LOG.md; the LiveSPICE commit must be `b4403c107a989813409424651eddfd400472f953` and ComputerAlgebra `20634f1c2465471133abb166a26b321e0003fe5b`.
  4. Create `docs/UPSTREAM_CHANGES.md` with the header `| File | Change | Reason (D-###) |`; every later edit of a file that came from upstream adds a row.
  5. Add `.gitattributes` with `tests/** text eol=lf` and `tests/**/*.f64 binary` and `tests/**/*.schx text eol=lf` (skill frozen-test-integrity rule 6), then `git add --renormalize tests` and confirm `sha256sum -c tests/FROZEN_MANIFEST.sha256` still exits 0.
  6. Change the editor window title and the About dialog to "Pedal Designer (based on SpiceForge)"; keep SpiceForge's LICENSE and CREDITS.md; append to CREDITS.md a section "Pedal Designer additions" listing iPlug2 (zlib-style), the VST3 SDK (MIT) and ngspice (BSD-3-Clause, test references only).
- Outputs: merged tree; docs/UPSTREAM_CHANGES.md; .gitattributes; README.md; CREDITS.md
- Evidence produced: none
- Done when: `git log --oneline | grep -c "Import SpiceForge 73b0f3f"` prints 1; `git submodule status --recursive` shows the two pinned commits; `sha256sum -c tests/FROZEN_MANIFEST.sha256` exits 0; `test -s docs/UPSTREAM_CHANGES.md`.
- Checkpoint: EXECUTION_LOG.md row; commit pushed
- On failure: if the fetch of the pinned commit fails, retry 3 times with 10 s back-off, then halt with BLOCKED.md. Never substitute a different commit.
- Gate: none
- Relevant decisions/claims: D-002, D-010, C-001, C-003
- Lessons applied: L-20261028T210000Z (CRLF in hash manifests, via skill frozen-test-integrity)
- Exclusive resources: none

### S-002 CI workflow
- Tier: T3
- Profile: software
- Depends on: S-001
- Inputs: plan/ENVIRONMENT.md (runner labels, action pins); plan/DECISIONS.md D-009, D-012
- Actions:
  1. Write `.github/workflows/ci.yml` with one job `test` (name `test (${{ matrix.os }})`), `strategy: {fail-fast: false, matrix: {os: [ubuntu-24.04, windows-2022]}}`, `runs-on: ${{ matrix.os }}`, `defaults: {run: {shell: bash}}`, `env: {RUNNER_CLASS: ${{ matrix.os }}}`, triggered on `push` and `pull_request`, with a `concurrency` group `ci-${{ github.ref }}`. Steps, each `run:` starting with `set -euo pipefail`:
     1. `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` with `submodules: recursive`;
     2. `actions/setup-dotnet@0f4a354dd5547a28c70b7853dbd95d5b67886e73` with `dotnet-version: 10.0.x`; `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` with `node-version: 22`; `actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97` with `python-version: '3.12'`;
     3. `sha256sum -c tests/FROZEN_MANIFEST.sha256`;
     4. Linux only: `sudo apt-get update && sudo apt-get install -y ngspice xvfb` plus the iPlug2 Linux packages listed in iPlug2's Documentation/cmake.md at commit 533d99d (copy the exact package list into the workflow in S-004);
     5. `cd SpiceForgeWebUI && npm ci && npm run build`;
     6. `dotnet build SpiceForge.slnx -c Release` and `dotnet publish PedalDesigner.Cli -c Release -o artifacts/pd` (the project exists from S-003; until then this step fails, which is expected);
     7. `python -m pip install -r tests/requirements.txt` and `python -m playwright install --with-deps chromium` (Linux) or `python -m playwright install chromium` (Windows);
     8. iPlug2 cache (from S-004 on): `actions/cache@55cc8345863c7cc4c66a329aec7e433d2d1c52a9` keyed `iplug2-533d99d-vst3-v3.8.1_build_84-${{ matrix.os }}` over `~/.cache/pedal-designer`, then `tools/ci/fetch_iplug2.sh` (written in S-004) which prints `IPLUG2_DIR=<path>` to `$GITHUB_ENV`;
     9. pluginval: download `https://github.com/Tracktion/pluginval/releases/download/v1.0.4/pluginval_<Linux|Windows>.zip`, check its SHA-256 against plan/ENVIRONMENT.md with `sha256sum -c`, unzip, and set `PLUGINVAL` to `tools/ci/pluginval.sh` (Linux; wraps `xvfb-run -a <pluginval> "$@"`) or the unzipped `pluginval.exe` (Windows);
     10. `PD_CLI="dotnet artifacts/pd/pd.dll" python -m pytest tests -p no:cacheprovider --junitxml=artifacts/junit.xml` (the job fails when any frozen test fails);
     11. `if: always()` step `python scripts/assert_tests_ran.py artifacts/junit.xml` (written in this step): exits 1 when the file is missing or reports zero tests (skill ci-gate-must-be-able-to-fail rule 8);
     12. `if: always()` `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` uploading `artifacts/junit.xml` as `junit-${{ matrix.os }}` with `if-no-files-found: error`.
  2. Write `scripts/assert_tests_ran.py` (parses the JUnit XML; prints the counts; exits 1 if `tests == 0` or the file is absent) and show it fails on an empty JUnit file and passes on one with a test case, committing both outputs to `docs/ci/assert_tests_ran_check.txt` (rule 7).
  3. Run `python -m pytest tests/test_ci_hygiene.py` locally.
- Outputs: .github/workflows/ci.yml; scripts/assert_tests_ran.py; docs/ci/assert_tests_ran_check.txt
- Evidence produced: T-080, T-081, T-082
- Done when: T-080, T-081, T-082 pass locally; docs/ci/assert_tests_ran_check.txt shows one non-zero and one zero exit; the workflow has run on the pushed head SHA (it is expected to be red at this point for tests owned by later steps; the step checks only that the run exists and that its JUnit artifact holds more than 0 tests).
- Checkpoint: EXECUTION_LOG.md row with the CI run URL and head SHA
- On failure: a workflow syntax error is fixed and re-pushed; `dotnet restore` failing follows the D-009 decision rule.
- Gate: none
- Relevant decisions/claims: D-009, D-012, C-023, C-024, C-027
- Lessons applied: L-20261029T000000Z (via skill ci-gate-must-be-able-to-fail), L-20261028T215000Z-vst3-validator-not-in-local-suite, L-20261203T101900Z-popen-breaks-the-windows-build
- Exclusive resources: none

### S-003 The `pd` command: render, controls, serve, server-op
- Tier: T2
- Profile: software
- Depends on: S-002
- Inputs: plan/DECISIONS.md Interfaces; SpiceForgeRenderer/Program.cs; SpiceForgeServer/Api.cs
- Actions:
  1. Create projects `PedalDesigner.Core` (class library, net10.0, references SpiceForge, Circuit, ComputerAlgebra, Util) and `PedalDesigner.Cli` (console, assembly name `pd`), add both to `SpiceForge.slnx`.
  2. Implement the dispatcher with the exit codes in Interfaces (0, 2, 4, 5, 6; never 3) and JSON output with `System.Text.Json`; every exception is caught at the top and reported as exit 6 with the message, except input errors (malformed XML, unknown types, bad values), which are exit 4. Load schematics with an `XmlReaderSettings` that sets `DtdProcessing = Prohibit` and `XmlResolver = null` (T-043).
  3. `render`: reuse SpiceForgeRenderer's logic (move its argument handling into `PedalDesigner.Core.Render` and call it from both the renderer and `pd`), reading and writing raw little-endian float64 at 48 kHz, LinearOversampler, 8x unless `--oversample`, iteration cap 8, no pot ramp.
  4. `controls`: list pots and switches as SchematicProcessor does (names are qualified from S-006 on).
  5. `server-op`: construct the server's op table (`Api`) without the WebSocket host and call one op; `serve`: start SpiceForgeServer with `--open none --audio None --port <p>` and print `URL: <url>` once listening.
  6. Reject subcircuit nesting deeper than 64 levels before building (T-042).
- Outputs: PedalDesigner.Core/, PedalDesigner.Cli/, SpiceForge.slnx, docs/UPSTREAM_CHANGES.md rows
- Evidence produced: T-006, T-010, T-011
- Done when: CI green for T-006, T-010, T-011 on both runners (T-042 and T-043 also call `preflight`, so they are owned by S-007 and S-008).
- Checkpoint: EXECUTION_LOG.md row with head SHA
- On failure: T-010/T-011 missing -80 dB: decision rule in plan/DECISIONS.md (halt at G-005 with figures); a sign-inverted output (error near +6 dB) means the fixture topology claim C-016 is wrong: write TEST_CHALLENGE.md, do not edit the test.
- Gate: G-005 only through the decision rule
- Relevant decisions/claims: D-003, D-009, D-011, C-012, C-013, C-016, C-017, C-019, C-031
- Lessons applied: L-20261104T100000Z-reproduce-latent-parsers-standalone, L-20261008T151500Z-reasoned-expected-value-wrong
- Exclusive resources: none

### S-004 iPlug2 shell spike (VST3 on both runners)
- Tier: T2
- Profile: software
- Depends on: S-002
- Inputs: plan/DECISIONS.md D-004; iPlug2 Documentation/cmake.md at 533d99d
- Actions:
  1. Write `tools/ci/fetch_iplug2.sh`: clone iPlug2 into `~/.cache/pedal-designer/iPlug2-533d99d` with `git clone https://github.com/iPlug2/iPlug2 <dir> && git -C <dir> checkout 533d99def597952eb046becd70c86adc34090ff2` if absent, then `cd <dir>/Dependencies/IPlug && ./download-vst3-sdk.sh v3.8.1_build_84`; verify `git -C <dir>/Dependencies/IPlug/VST3_SDK rev-parse HEAD` prints `3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96`; print `IPLUG2_DIR=<dir>`.
  2. Write `tools/ci/pluginval.sh` (`exec xvfb-run -a "$PLUGINVAL_BIN" "$@"`).
  3. Write the template `PedalDesigner.Export/Template/` as a minimal iPlug2 effect (one pot parameter passing audio through gain), with IGraphics and a knob, and a CI job step that configures and builds its VST3 target with CMake (Ninja on Linux; the iPlug2 `windows-vs2022` preset on Windows), then asserts the bundle and its binary exist (`x86_64-linux/<Name>.so` or `x86_64-win/<Name>.vst3`) and runs pluginval at strictness 5.
  4. Copy the exact Linux package list from iPlug2's Documentation/cmake.md at 533d99d into ci.yml step 4.
- Outputs: tools/ci/fetch_iplug2.sh, tools/ci/pluginval.sh, PedalDesigner.Export/Template/, ci.yml additions
- Evidence produced: none (spike; the frozen T-024 runs in S-010)
- Done when: on both runners, the template's bundle binary exists and pluginval prints `SUCCESS` and `Num plugins found: 1` (CI log quoted with the head SHA in EXECUTION_LOG.md).
- Checkpoint: EXECUTION_LOG.md row
- On failure: follow D-004's rule: after following iPlug2's documented dependencies, a Linux VST3 build that still fails switches the shell to DPF, recorded in DEVIATIONS.md, and halts at G-004 before S-010.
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
  2. Wire it into `pd value parse` and into the server's `values.check` before its existing check (record the edit in docs/UPSTREAM_CHANGES.md).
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
- On failure: if SpiceForge's own validation checks (`dotnet run -c Release --project SpiceForge.Validate -- dynamic`) regress, fix before continuing.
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
  2. `pd block capture`, server ops `blocks.capture` and `blocks.list` (library folder default `<settings>/blocks/`, overridable by the `library` argument).
- Outputs: PedalDesigner.Core/Blocks.cs; server ops
- Evidence produced: T-040, T-041, T-042, T-052
- Done when: CI green for T-040, T-041, T-042, T-052.
- Checkpoint: EXECUTION_LOG.md row
- On failure: if the replaced schematic renders differently by more than -120 dB, compare the node lists of both with `server-op circuit.check` and fix the wiring.
- Gate: none
- Relevant decisions/claims: D-006, C-007, C-029
- Lessons applied: none beyond those in S-006
- Exclusive resources: none

### S-009 C++ emitter and runtime
- Tier: T1
- Profile: software
- Depends on: S-006
- Inputs: plan/DECISIONS.md D-003, D-008; SpiceForge CompiledCircuit.cs, CircuitInterpreter.cs, LinearPortReduction.cs, ExpressionEvaluator.cs, Oversampler.cs, SchematicProcessor.cs
- Actions:
  1. List, for every live array the step lambda reads, the routine that writes it at run time (lesson L-20261210T194600Z) in `docs/export/ENGINE_INVENTORY.md`.
  2. Implement `CppEmitter` (ExpressionVisitor) for the node and call inventory in D-003, refusing anything else with exit 4; emit `Engine.hpp/.cpp` for both lambdas and the array data; format every number through one function that writes a round-trippable literal (`R` format, `std::numeric_limits` for infinities; lesson L-20261009T120007Z).
  3. Port `SolveLinearStep`, `LinearPortReduction.Update` and helpers, the step driver, `LinearOversampler` and the control layer to `pd_runtime.hpp`; each ported routine carries a comment naming its C# source file and line range at 73b0f3f.
  4. Write `harness/pd_engine_render.cpp` (Interfaces), the manifest, NOTICE.txt and `Plugin.hpp` with `constexpr int kNumParams = n;`.
  5. Validate `--name` and `--out` as D-008 states before writing anything.
  6. Expose `pd export emit` and server op `export.emit`.
- Outputs: PedalDesigner.Export/ (emitter, runtime, templates); docs/export/ENGINE_INVENTORY.md
- Evidence produced: T-020, T-021, T-022, T-023, T-026, T-027, T-028, T-053
- Done when: CI green for T-020, T-021, T-022, T-023, T-026, T-027, T-028, T-053 on both runners. On Linux the tests compile with `CXX=g++`. On Windows the job first runs `tools/ci/msvc_env.sh` (written in this step), which calls `vcvars64.bat` of the Visual Studio 2022 installation found by `vswhere.exe -latest -property installationPath` through `cmd //c` and appends the resulting INCLUDE, LIB and PATH to `$GITHUB_ENV`, and then sets `CXX=cl` (knowledge item K-20261009T092107Z: cl.exe needs the vcvars environment).
- Checkpoint: EXECUTION_LOG.md row
- On failure: T-022 misses: decision rule in plan/DECISIONS.md. An untranslatable node: decision rule (add a translation plus a non-frozen unit test).
- Gate: G-005 only through the decision rule
- Relevant decisions/claims: D-003, D-004, D-008, C-005, C-017, C-031
- Lessons applied: L-20261210T194600Z-engine-scope-read-from-one-file, L-20261009T120007Z-emitted-float-literals-invalid-or-subnormal, L-20261007T150800Z-host-facing-accessors-missing, L-20261009T161100Z-audio-thread-takes-mutex-and-copies-vectors-not-in-premortem
- Exclusive resources: none

### S-010 Export build to VST3
- Tier: T2
- Profile: software
- Depends on: S-004, S-009
- Inputs: PedalDesigner.Export/Template from S-004; plan/DECISIONS.md D-004, D-008
- Actions:
  1. Turn the S-004 template into the generated project: one IVKnobControl per pot and one IVSwitchControl (2 positions) or IVTabSwitchControl (more) per switch, labels from the manifest, at most 6 per row; parameters static with ids 0..n-1; `OnReset` runs `Engine::reset()`; the audio callback allocates nothing and takes no lock (parameter changes go through iPlug2's parameter values read at block start).
  2. Unique plug-in ID from SHA-256 of the name (D-008); manufacturer `QcPd`.
  3. `pd export build <dir> [--iplug2 <path>]`: check `cmake`, a compiler and `git` (when no `--iplug2`) with a PATH search before anything else and exit 5 listing the missing ones; otherwise configure and build the VST3 target and assert the bundle binary exists; print `{"vst3": <path>}`.
  4. Server op `export.build` and an editor-side progress message.
- Outputs: PedalDesigner.Export/Template/ (final); CLI and server additions
- Evidence produced: T-024, T-025
- Done when: CI green for T-024 and T-025 on both runners.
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
  1. Implement `pd bench` for the C# engine (SchematicProcessor at 128-sample blocks, Stopwatch around each block, `--pot-sweep` moving every pot with a 0.5 Hz triangle) and for the exported engine (`--engine cpp`: compile the harness's library form and time blocks in a small native bench program built by the command).
  2. Record the first measured figures per runner in `docs/perf/BASELINE.md` (head SHA, runner, figures). These figures are records only; the frozen thresholds stay.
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
- Inputs: SpiceForgeWebUI; DesignDocs/UISpec.md; tests/test_ui_smoke.py (data-testid values)
- Actions:
  1. Add `data-testid` attributes: `open-file-input` (the hidden file input used by Open), `schematic-canvas`, `symbol-<ComponentName>` on each symbol's group, `property-<PropertyName>` on each properties-panel field.
  2. Pre-flight: a toolbar button `preflight-run` and a panel `preflight-panel` listing each problem with its code and message; clicking a problem selects its elements.
  3. Blocks: a toolbar button `block-capture` enabled when the selection is capturable, opening a dialog for the block name and port names; a "My Blocks" section in the component library listing `blocks.list`.
  4. Export: a toolbar button `export-open` opening a dialog with `export-name`, an output folder chooser and a Build button; it shows the `toolchain-missing` list in plain words when the build exits 5.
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
  1. README: how to build, run the editor, enter values, run pre-flight, capture blocks, export a VST3 (with the toolchain needed on each platform) and the version-1 limitations. Each behaviour sentence names the test that shows it (lesson L-20261009T234120Z).
  2. `docs/LICENSES.md`: the licences of everything an exported plug-in contains (D-010).
- Outputs: README.md; docs/LICENSES.md
- Evidence produced: none
- Done when: `grep -c "T-0" README.md` prints at least 8; docs/LICENSES.md names iPlug2, the VST3 SDK and SpiceForge.
- Checkpoint: EXECUTION_LOG.md row
- On failure: n/a
- Gate: none
- Relevant decisions/claims: D-010
- Lessons applied: L-20261009T234120Z-readme-claims-not-tied-to-a-test-or-to-the-segmentation-condition, L-20261102T232000Z-american-conventions-and-us-sources-for-british-english-user
- Exclusive resources: none

### S-REVIEW Code review
- Tier: T2 (fresh context; authored none of the code)
- Profile: software
- Depends on: S-013
- Inputs: `git diff gen-20261210T175941Z-pedal-designer..impl-20261210T175941Z-pedal-designer`; tests/
- Actions:
  1. Review the full diff for bad code and anti-patterns, untested code paths (each mapped to a frozen test or named as a gap), security issues (XML parsing, paths, process launching in `export build`, the server's token and origin checks unchanged) and dependency currency (`dotnet list package --outdated`, `dotnet list package --vulnerable`, `npm outdated` in SpiceForgeWebUI).
  2. Classify findings by Global Rule 4; fix Critical and High before any later step; record every fix of the implementer's own mistake as a lesson in the same commit (skill plan-record-integrity rule 5).
- Outputs: reviews/CODE_REVIEW.md (each finding linked to its fix commit or an R-### entry)
- Evidence produced: none
- Done when: reviews/CODE_REVIEW.md exists, lists every finding with severity and status, and has no open Critical or High finding; the frozen suite is still green in CI on the head SHA.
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
  2. Every confirmed break becomes a new frozen test through the Phase 2 machinery (unfreeze, add, red-verify, re-freeze, recorded as an amendment D-###) or an accepted R-### with severity; Critical and High breaks block S-INTEGRATE.
- Outputs: reviews/ADVERSARIAL_REVIEW.md
- Evidence produced: new tests if any
- Done when: reviews/ADVERSARIAL_REVIEW.md lists every attempt with its outcome and has no open Critical or High break.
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
  1. `tools/listen/make_di.py --seed 20261210 --out build/listen/di`: six 4 s mono 48 kHz float64 DI phrases (low E chug, open chord strum, single-note melody, palm-muted riff, slow arpeggio, high lead line) from a Karplus-Strong model, peak 0.5.
  2. References: `tools/listen/make_listen_refs.py` runs make_refs.py's method (ngspice, PWL, LinearOversampler operator) for clipper and rc2 on each phrase: 12 files `build/listen/ref/<circuit>-<phrase>.wav` (24-bit, 48 kHz). Candidates: the exported engines' harness renders of the same: `build/listen/cand/<circuit>-<phrase>.wav`.
  3. Before building pairs, compute per stem the rms error of candidate against reference and require <= -80 dB (the frozen threshold of T-023); record the table in `build/listen/METRICS.md`.
  4. Pairs: `python tools/listen/make_blind_pairs.py --ref build/listen/ref --cand build/listen/cand --out build/listen/bundle --seed <seed> --fs 48000 --window start` with seed 1 in round 1 and a new seed every round; write `build/listen/bundle/SHEET.md` (instructions and blank answer lines A/B, no key).
  5. Run T-070 with `LISTEN_BUNDLE=build/listen/bundle LISTEN_SOURCES=build/listen/ref`; it must pass before anything is delivered.
  6. Demos: event files `tools/listen/demos/*.txt` (phrase, circuit, automation) rendered headlessly through the exported TS-9 and Fuzz Face engines with the plug-in's 5 ms pot ramp (`--ramp-ms 5`) into `demo-NN-<topic>.wav`: each phrase through each pedal; each pot swept 0 to 1 over 4 s; TS-9 with its first pot jumped at 2 s.
  7. Evidence: commit with message containing `[gate-evidence G-LISTEN]`; a CI job (own concurrency group `evidence-G-LISTEN`) builds the bundle and demos and pushes them with `SHA256SUMS` and `ATTRIBUTION.md` to the orphan branch `evidence/G-LISTEN`. All material is project-made and redistributable, so the branch holds pairs and demos.
  8. Open GATE-G-LISTEN-r1.md with the zip URL `https://github.com/qualitycoding/pedal-designer/archive/refs/heads/evidence/G-LISTEN.zip` and per-file raw URLs, METRICS.md, and the questions in plan/GATES.md.
  9. After the response, score with `python tools/listen/score_blind.py --key build/listen/bundle/key.json.b64 --answers <letters>` and record seed, score, p-value and the verbatim remarks in the gate record.
- Outputs: tools/listen/; GATE-G-LISTEN-r<N>.md; branch evidence/G-LISTEN
- Evidence produced: T-070
- Done when: T-070 passes on the bundle; GATE-G-LISTEN-r<N>.md has Status ANSWERED with response `proceed` or `proceed-with-rescope: <text>`, and the score meets the frozen pass condition (at most 8 of 12 correct) or the response explicitly accepts it.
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
  2. Remove from the branch what stays off `main` per D-014 (`git rm -r --cached research premortem .checkpoints lessons knowledge` in a commit titled "Keep planning records off main (D-014)"; they remain on the generation branch).
  3. Open a pull request from `impl-20261210T175941Z-pedal-designer` to `main` whose description lists the steps completed, the gate records, DEVIATIONS.md, the review reports, links to both branches, and ends with the pull-request attribution line in HANDOFF.md. Wait for every check on its head commit.
- Outputs: pull request; EXECUTION_LOG.md row with its URL
- Evidence produced: none
- Done when: the pull request exists, every check on its head commit is green, and its URL is in EXECUTION_LOG.md. The implementer does not merge.
- Checkpoint: EXECUTION_LOG.md row
- On failure: a red check is fixed on the branch; never force-push `main` or bypass checks.
- Gate: none
- Relevant decisions/claims: D-014, A-014
- Lessons applied: L-20261101T042000Z-commit-gate-records-with-the-response
- Exclusive resources: none

### S-RETRO Retrospective
- Tier: T2 (fresh context)
- Profile: software
- Depends on: S-INTEGRATE
- Inputs: EXECUTION_LOG.md, commits, DEVIATIONS.md, BLOCKED.md, TEST_CHALLENGE.md, GATE-*.md, CI history, research/PRIOR_KNOWLEDGE.md, lessons/, knowledge/ (from the generation branch)
- Actions: protocol 3.7.1 as restated in HANDOFF.md: a T4 agent collects the inputs into `retro/DIGEST.md`; the T2 agent answers questions 1 to 6, including the "Protocol performance" table, and writes lessons, knowledge items and source-register additions.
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
- Inputs: lessons/, knowledge/; A-015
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
