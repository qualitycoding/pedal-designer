# Decisions (D-###), interfaces and decision rules

## Architecture decisions

### D-001 Create `main` before the generation branch
- Decision: the planner pushed a one-file commit (`README.md`, 0b58437) to `main` of the empty repository before pushing the generation branch.
- Reason: GitHub makes the first pushed branch the default branch; pushing `gen-*` first would have made it the default, and the intake route (A-014) needs `main`. `default_branch` was read back from api.github.com after the push (skill git-push-access-and-credentials rule 9).

### D-002 Fork SpiceForge into this repository
- Decision: the application is SpiceForge (C-001: MIT) at commit `73b0f3f04f512b176db4f7f6ab7d9587c00e26bd`, merged into `main`'s history with `git merge --allow-unrelated-histories` from a remote `upstream`, so upstream history and attribution are kept and later upstream changes can be merged. Its submodules (`Dependencies/LiveSPICE`, `SpiceForgePlugin/Dependencies/AudioPlugSharp`) keep the commits that pin records.
- New code lives in new projects `PedalDesigner.Core` (values, pre-flight, blocks, control naming), `PedalDesigner.Export` (C++ emitter and project writer), `PedalDesigner.Cli` (the `pd` command) and additions to `SpiceForgeServer` and `SpiceForgeWebUI`. Upstream files are edited only where a feature needs it; each edit is listed in `DEVIATIONS.md`-style notes in `docs/UPSTREAM_CHANGES.md` (created in S-001).
- Branding: the window title and README say "Pedal Designer, based on SpiceForge"; SpiceForge's LICENSE, CREDITS.md and copyright lines stay. The app never presents itself as SpiceForge.
- Rejected: LiveSPICE alone (Windows-only WPF user interface, pots re-solve, C-002); a new editor and solver from scratch (scope); PedalSpice and the erelguitars simulator (closed source).

### D-003 Exported engine: emit C++ from SpiceForge's compiled code, port the rest
- Decision: `PedalDesigner.Export` builds the circuit as `SpiceForgeRenderer` does (dynamic pots and switches, LinearOversampler, 8x, Newton iteration cap 8; C-031). The editor's preview must hear the same engine: upstream's server defaults are 4x, sinc, cap 32 (SpiceForgeServer/SettingsStore.cs 71-78, Simulating/Simulation.cs 309-312; pre-mortem PM2-01), so S-003 changes both to linear, 8x, cap 8, and the new op `export.engineSettings` reports `{"preview": {...}, "export": {...}}` (each `{"oversample", "iteration_cap", "resampling"}`); `export.emit` refuses (exit 4) a document whose effective simulation options differ from the export's and produces a C++ engine made of:
  1. the step lambda (`CompiledCircuit`'s `StepFunction`, C-005) and the linear-term Jacobian evaluator lambda (`ExpressionEvaluator`, created in `CircuitInterpreter`), both translated by `CppEmitter`, an `ExpressionVisitor` that handles exactly the node types and calls listed in C-005 (arithmetic, comparisons, Condition/IfThen, Block with variables, Assign, Label/Goto loops, Convert, array access, constants, `Math.Abs/Log/Min`, `ComputerAlgebra.LinqCompiler.StandardMath` functions mapped to `<cmath>`, `CircuitInterpreter.SolveLinearStep`). `StandardMath.If` is emitted as a function call that evaluates both arguments, as C# does. Parameter names are sanitised to `v<n>`. Array constants are mapped by reference identity to generated arrays with their contents.
  2. a hand-written port in `pd_runtime.hpp` of `CircuitInterpreter.SolveLinearStep`, `LinearPortReduction.Update` and its helpers (`Through`, `Keep`, `Fold`, the learned masks exported as data), the step driver (time, history rotation, output copy), `LinearOversampler`, and the control layer of `SchematicProcessor`: wiper taper through LiveSPICE's `SweepType` with the clamp to [1e-3, 1-1e-3], pot and switch ramps, ganging by group and Speaker V0dBFS scaling.
  3. the DC operating point that the analysis computes at the export-time control positions, written into the generated code as the initial `history` and `y`.
- Sample rates (pre-mortem PM-01): the step size is compiled into the lambda, so the exporter compiles and emits one engine per host rate in {44100, 48000, 88200, 96000} Hz (each with its own DC state) and the plug-in selects one in `OnReset` from the host's rate. At any other rate the plug-in passes its input through unchanged and its editor shows "Unsupported sample rate: <rate> Hz (supported: 44.1, 48, 88.2, 96 kHz)". `pd render`, `pd bench` and the harness take `--rate` (default 48000). The engines are emitted as one class per rate behind one `Engine` interface.
- Taking the lambda (PM-03): the exporter never reads the process-wide static `CompiledCircuit.LastStepForTesting`. S-009 adds an instance property `StepLambda` to `CompiledCircuit` (an upstream edit listed in docs/UPSTREAM_CHANGES.md) that holds the tree of that instance, and the exporter reads it from the instance it built.
- Plug-in audio path (PM-10, PM2-05, PM2-10): all per-block DSP lives in `src/pd_plugin_dsp.hpp` (no iPlug2 dependency): it takes host-normalised parameter values and the host rate, converts them (pot: wiper = value; switch: position = round(value × (positions − 1))), applies ramps, sums stereo to mono, sets FTZ/DAZ and does non-finite recovery; `ProcessBlock` only calls it, and `pd_engine_render` and `pd_engine_bench` call the same code after converting their plain values to normalised ones, so the parity tests exercise the plug-in's own path. Settled snapshots: when state is restored, the main thread (iPlug2 `OnRestoreState`) runs the 0.5 s zero-input settle for the restored positions at the current rate into the inactive one of two snapshot slots and publishes it with an atomic index; the audio thread adopts a newly published slot at block start and never waits; after a rate change `OnReset` only selects the engine and, until the main thread has settled the new rate, starts from the export-time DC state. Nothing in `OnReset` or `ProcessBlock` settles. The audio callback sets flush-to-zero and denormals-are-zero for its duration (`_MM_SET_FLUSH_ZERO_MODE` and `_MM_SET_DENORMALS_ZERO_MODE`, restored on exit), allocates nothing, takes no lock, and after each block checks its output and state for non-finite values: if any, it restores the snapshot and outputs zeros for that block.
- The emitter refuses (exit 4, naming the node type or method) any node or method it does not translate, including `CallSegment` (black-box mode) and delegates compiled by `Module.Compile` for functions outside `StandardMath`.
- Ramps: the plug-in uses SchematicProcessor's pot ramp (5 ms) and switch ramp; the headless harness `pd_engine_render` takes `--ramp-ms` (default 0) so that it matches `pd render`, which has no ramp by default (C-019).
- Contract: the emitted engine reproduces `pd render` on the same input and automation to -100 dB (T-022) and meets the ngspice references (T-023). Bit-identity is not promised: FMA contraction and libm differences change the last bits (R5 report, C-005), so the generated project compiles with `-ffp-contract=off` (GCC/Clang) and `/fp:precise` (MSVC), and the fixture set excludes circuits that SpiceForge's own lessons show amplify roundoff (Orange Squeezer, Rat at 0.5 input).
- Rejected alternatives: WDF through chowdsp_wdf or wdf_compiler (needs a tree decomposition and R-type adaptors, and its output would not match the live simulation, so the owner would hear a different pedal in the DAW); Faust `wdmodels.lib` (same parity problem); a per-design .NET plug-in through AudioPlugSharp (runs the .NET runtime in the DAW; A-005 chose C++); a NAM capture (static knob snapshots); translating only the step lambda (pots would be fixed: C-005 as weakened by R5).

### D-004 Plug-in shell: iPlug2 with VST3 SDK v3.8.1, generic IGraphics editor
- Decision: the generated project uses iPlug2 at `533d99def597952eb046becd70c86adc34090ff2` and the VST3 SDK tag `v3.8.1_build_84`, both cloned by the export into a cache (`<cache>/iPlug2-533d99d`), the SDK through iPlug2's `Dependencies/IPlug/download-vst3-sdk.sh v3.8.1_build_84`. The editor is IGraphics (NanoVG): one knob per pot and one switch control per switch, labelled with the circuit's control names, in a grid of at most 6 controls per row.
- Correction recorded: iPlug2's licence is zlib-style, not MIT (C-010); it is permissive and compatible with this repository's MIT licence. A-005 is read with this correction.
- The SDK tag is always passed explicitly (`download-vst3-sdk.sh` fetches `master` without one), and every build step asserts that the bundle and its binary exist (`<Name>.vst3/Contents/x86_64-linux/<Name>.so` on Linux, `<Name>.vst3/Contents/x86_64-win/<Name>.vst3` on Windows), because iPlug2's CMake skips the VST3 target with only a status message when the SDK is missing (VST3.cmake:84; R5 report).
- Linux build dependencies for IGraphics (X11/xcb, GL, GTK3, freetype, fontconfig development packages) are installed in CI from the list in iPlug2's Documentation/cmake.md at the pinned commit; pluginval runs under `xvfb-run -a` on Linux through the wrapper `tools/ci/pluginval.sh`, which CI passes as `PLUGINVAL`.
- Parameter names are written into Plugin.cpp as C++ string literals produced by JSON escaping (names are ASCII by D-006; a non-ASCII control name is refused by `export emit` with exit 4).
- Parameters are static: one VST3 parameter per pot (0 to 1, default the export-time wiper) and one per switch or switch group (stepped, `positions - 1` steps; the harness and the engine API take the position index 0..positions-1), in the order `pd controls` lists them, with parameter IDs 0..n-1. Pot tapers stay inside the circuit (LiveSPICE's `SweepType`), so the host's 0 to 1 value is the wiper position, exactly as the live app's knob.
- Decision rule (spike first, S-004): if the iPlug2 Linux VST3 build of the template fails on `ubuntu-24.04` after following iPlug2's documented Linux dependencies, switch the shell to DPF (ISC-style licence; research/rounds/round-1.md source 7), record it as a deviation, and halt at G-004 before building on it.

### D-005 RKM and SI value entry
- Decision: `PedalDesigner.Core.Values.Parse(text, expectedUnit)` accepts, after trimming:
  1. SI forms: a decimal number (optionally with an exponent), an optional SI prefix (p n u µ μ m k M G) and an optional unit suffix, for example `4.7k`, `4.7 kΩ`, `100n`, `10 µF`, `9V`. The result must be a constant, finite number: LiveSPICE's `Quantity.Parse` also accepts symbolic expressions such as `foo`, and those are refused here. RKM forms (rule 2) are tried first;
  2. RKM forms matching `^([0-9]*)([pnuµμmRrkKMG])([0-9]+)$` or `^([0-9]+)([pnuµμmRrkKMG])$`, optionally followed by the expected unit's suffix: for resistance `Ω` (U+2126 or U+03A9), `ohm` or `ohms` in any letter case; for the others `F`, `H`, `V`, `A`. The letter is the decimal point and the multiplier: p 1e-12, n 1e-9, u µ μ 1e-6, m 1e-3, R r 1, k K 1e3, M 1e6, G 1e9. At least one digit must appear. `R` and `r` are accepted only for resistance.
- Output: the value as a double and the canonical LiveSPICE string (`Quantity.ToString()`), which is what the schematic stores, so files stay `.schx` compatible (SpiceForge AGENTS.md).
- Refused (exit 4): empty text, two letters (`4k7k`), a unit that is not the expected one (`4k7F` for a resistor), `R` for a capacitor, negative values for R, C and L, and non-finite results.
- The server's `values.check` op applies this parser before its existing check, so the properties panel accepts `4k7` and shows `4.7 kΩ`.

### D-006 Blocks ("My Blocks")
- Decision: a block is a LiveSPICE subcircuit schematic (`.schx`) in the block library folder (`blocks` inside SpiceForgeServer's settings folder; S-008), using LiveSPICE's `Port` components as its terminals (C-007).
- Block names follow D-008's name rule (including its reserved-name refusal). Capturing onto an existing block file is refused with exit 4, leaving it untouched, unless `--overwrite` (CLI) or `"overwrite": true` (server op) is given; `--replace-out` refuses an existing file the same way (PM-06; T-045).
- Capture (`pd block capture`, server op `blocks.capture`): the selected symbols and the wires wholly inside the selection are copied into the block file. Every connection between a selected terminal and an unselected element becomes a `Port`; ports are named `P1..Pn` in order of the boundary point's (y, x) unless the caller supplies names; boundary points on the same node share one port. The selection must not contain `Input`, `Speaker` or `Port` components (refused, exit 4).
- With `--replace-out`, the parent schematic is rewritten with the selection replaced by one instance of the block, wired to the same nodes, so the circuit is unchanged (T-040).
- Control naming (C-007 weakened, C-028): every pot, switch and group inside a subcircuit instance is named by its instance path, `<instance>/<name>` (for example `X1/Treble`; nested `X1/X3/Tone`). `pd controls`, the server's control list, the renderer, saved positions and the exporter all use these names, and matching is on the full name only: a top-level `Treble` never moves `X1/Treble`, and a group `Gain` inside a block becomes `X1/Gain` and `X2/Gain`, so groups gang within an instance but never across instances. Top-level names are unchanged. This replaces SpiceForge's `X1.Treble` prefix and its fallback matching on bare names and groups (`DynamicPots.Matches`, `CircuitLoader.SetPots`), listed in docs/UPSTREAM_CHANGES.md.
- A placed block is embedded in the parent file as a `Circuit` component holding its components and their node connections (C-029, read from `Subcircuit Tone Stacks.schx`), so parent files keep working when the library moves; the library file is only the source for placing new instances.
- LiveSPICE embeds a subcircuit's components in the parent file (C-029), so a block cannot reference itself by path; the hostile case is depth: a schematic nesting subcircuits deeper than 64 levels is refused with exit 4 before it is built (T-042).

### D-007 Pre-flight checks
- Decision: `pd preflight` (server op `preflight.run`) runs LiveSPICE's own build check (C-020) and adds these checks, each with a stable code and a plain-English message naming the components involved:

| Code | Level | Condition |
|---|---|---|
| `NO_GROUND` | error | no Ground component |
| `NO_INPUT` | error | no Input component |
| `NO_OUTPUT` | error | no Speaker component |
| `UNCONNECTED_TERMINAL` | warning | a terminal on no node shared with another terminal (existing check) |
| `DUPLICATE_NAME` | error | existing check |
| `NO_DC_PATH` | error | a node with no path to ground through resistors, inductors, sources, rails, closed switches, pots or junction devices (capacitors only) |
| `SHORTED_SOURCE` | error | a Rail or voltage source whose terminals are on the same node |
| `DC_NOT_CONVERGED` | error | the DC operating point cannot be solved |
| `INVALID_VALUE` | error | a component property fails its class's check (below); LiveSPICE's `Quantity.Parse` accepts arbitrary symbols that only fail when solving (R5 report) |
| `BJT_CUTOFF` | warning | at the DC operating point a BJT's collector current is below 1 µA in magnitude (a voltage threshold misfires on germanium devices; PM2-13) |

- Not in version 1 (no fixture could be built and verified at planning time): op-amp-at-rail and BJT-saturation warnings. They are listed in the README's known limitations.

- Property classes for INVALID_VALUE (PM-12): (a) quantities with a unit (resistance, capacitance, inductance, voltage, current, impedance): parsed by D-005, finite, except that `∞` is allowed for impedance-type properties (`Impedance` of Input and Speaker); (b) unitless numerics (diode `IS`, `n`; BJT `BF`, `BR`; and every other property whose declared type is a number): must evaluate to a finite constant through `Quantity.Parse`; (c) enumerations and text (`Sweep`, `Type`, `Wipe`, `Name`, `Group`, `PartNumber`): not checked.
- The DC operating point is LiveSPICE's initial conditions from the analysis (the same values the engines start from).

### D-008 Export project and build
- `pd export emit <schematic> --out <dir> --name <PluginName>` writes: `CMakeLists.txt`, `src/Engine.hpp`, `src/Engine.cpp` (generated), `src/pd_runtime.hpp` (copied), `src/pd_plugin_dsp.hpp` (copied), `src/Plugin.hpp`, `src/Plugin.cpp`, `config.h` (iPlug2 configuration), `harness/pd_engine_render.cpp` (headless renderer used by tests), `export.json` (manifest; schema in Interfaces below) and `NOTICE.txt` (iPlug2, VST3 SDK and SpiceForge notices).
- `--name` must match `^[A-Za-z][A-Za-z0-9 _-]{0,47}$` and must not be a Windows reserved device name (CON, PRN, AUX, NUL, COM1 to COM9, LPT1 to LPT9, any letter case, with or without an extension); anything else is refused with exit 4. The CMake target and bundle name is the name with spaces replaced by `_`; the display name keeps the spaces (PM-17). `--out` must be an empty or non-existent directory; the emitter never writes outside it (T-026).
- `pd export build <dir> [--iplug2 <path>]` configures and builds the VST3 target with CMake. If `cmake`, a C++ compiler or `git` (when no `--iplug2` is given) is missing, it exits 5 with `{"error":"toolchain-missing","missing":[...]}` and builds nothing (T-025).
- The plug-in's unique ID (`plugin_id`, and the VST3 class UIDs derived from it) is the hex SHA-256 of the UTF-8 text: the name and a newline, then for each parameter in id order `name<TAB>kind<TAB>steps` and a newline; so a re-export that changes the controls is a different plug-in and a DAW reports the old one missing instead of re-mapping saved automation (PM-05; T-033). The four-character plug-in code is the first 4 characters of the base-62 form (alphabet `0-9A-Za-z`, most significant digit first) of that hash as an integer, written to config.h as `#define PLUG_UNIQUE_ID '<code>'`; the manufacturer code is `#define PLUG_MFR_ID 'QcPd'` (T-033). The bundle file name is `<Target>-<code>.vst3`, so a re-export with a new layout does not overwrite the old bundle (PM2-18).
- Channels: `PLUG_CHANNEL_IO "1-1 1-2 2-2"`; a stereo input is summed to mono before the engine and the mono output is copied to both outputs (PM-17).
- Toolchain detection (PM-09): on Windows, `export build` finds Visual Studio with `%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath` (any version 17 or later), imports `vcvars64.bat`'s environment into the child processes, and configures with `-G Ninja` when `ninja` is present, otherwise with the Visual Studio generator that `cmake --help` lists for the found version; on Linux it requires `cmake`, `ninja`, `pkg-config` and a C++ compiler. The VST3 SDK and iPlug2 are fetched with plain `git` calls made by `pd` itself, not with iPlug2's bash script, so no bash is needed on Windows. Missing pieces are reported with exit 5 as before.
- Cache (PM-14, PM2-17): the cache folder is `$PD_CACHE_DIR` when set, otherwise the platform default; the fetch clones into `<cache>/tmp-<pid>`, verifies the iPlug2 commit, the VST3 SDK commit `3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96` and a clean `git status`, then renames into place; a lock file `<cache>/lock` serialises fetches; a cached folder that fails verification is deleted and fetched again.
- Server-side builds (PM-20, PM-23): `export.build` accepts only directories that `export.emit` wrote in the same server session (a registry keyed by path, with the manifest's `engine_sha256` re-checked) and runs asynchronously, sending progress events; the editor shows them.
- Cost warning (PM-15, PM2-14, PM2-15): pre-flight and the editor's export dialog (not `export emit`, to keep emits fast) run a 1 s `pd bench` of the design at 96 kHz, the highest supported rate, and add a warning (`OVER_BUDGET`, pre-flight warning level) when the mean exceeds A-016's budget scaled to that rate; the README states that designs above that size stutter live and in a DAW.

### D-009 Where verification runs
- The planning sandbox cannot build or run C# code (C-022: classifier refusal; NuGet unreachable, C-021). Every check that needs the app runs in CI on the target repository (GitHub Actions, `ubuntu-24.04` and `windows-2022`), and the implementer reads results through api.github.com check runs and annotations (public repository), or locally where its own environment can build.
- The frozen acceptance suite is black-box: Python tests drive the `pd` command named by the environment variable `PD_CLI`, so the same tests ran red at planning time against a stub (`tests/stub/pd_stub.py`) and run green against the real CLI.

### D-010 Licences of what is shipped
- The repository is MIT (A-007). Code brought in: SpiceForge, LiveSPICE, ComputerAlgebra, AudioPlugSharp, NAudio (MIT), UILayout (MPL-2.0, file level, unmodified), MonoGame (MS-PL) for the existing generic plug-in only. Exported plug-ins contain generated code, `pd_runtime.hpp` (this repository, MIT), iPlug2 (zlib-style) and the VST3 SDK (MIT); their `NOTICE.txt` carries those notices. No ASIO SDK code is used (C-025). The generic AudioPlugSharp plug-in from SpiceForge stays as upstream ships it and is not part of this plan's deliverables.

### D-011 Accuracy references
- Engine accuracy is checked against ngspice 42 references made by a committed script (`tests/fixtures/make_refs.py`, from spike SP02) from hand-written netlists of LiveSPICE's test schematics `Floating Diode Clipper` and `Passive 2ndOrder Lowpass RC` (C-016), with LiveSPICE's thermal voltage (TEMP = TNOM = 21.0246 degC, C-015), diode cards with IS and N only, and the LinearOversampler operator applied to the reference (C-013, C-017). Each reference records what it was built for in `refs/README.md`: 8x, linear resampling, iteration cap 8. Scope: one memoryless nonlinear and one linear circuit; nonlinear circuits with memory are covered by C++/C# parity (T-022) and listening (S-LISTEN), because at 8x BDF2's own error on such a circuit is near -82 dB (C-014) and a -80 dB gate there would be meaningless (R5 report).

### D-012 CI matrix
- `ubuntu-24.04` and `windows-2022` jobs, `fail-fast: false`, run: build, the frozen pytest suite, export build, pluginval. No ARM64, libc-variant or oldest-toolchain jobs: A-004 supports x64 Windows and Linux only and the app is distributed only as source in version 1 (waiver of protocol 3.9 item 3, recorded here).

### D-013 Mutation testing opt-out
- `S-MUTATE` is omitted. The correctness gate for the engine and exporter is reference comparison (ngspice and C#/C++ parity) whose failure modes mutation testing of C# or generated C++ would not add to; mature C# mutation tooling (Stryker.NET) needs NuGet, which the planning sandbox cannot reach to measure a baseline. The adversarial review (S-ADVERSARIAL) covers the value parser and file handling instead.

### D-014 Planning artifacts on `main`
- Travel to `main` in the pull request: `HANDOFF.md`, `plan/`, `tests/`, `EXECUTION_LOG.md`, `DEVIATIONS.md`, `docs/`, `tools/`, `reviews/`, and `scripts/` except `scripts/cold_read_check.py` and `scripts/check_register.py` (planning tools). Stay off `main`: `research/`, `premortem/`, `.checkpoints/`, `lessons/`, `knowledge/`, `retro/`, `RETROSPECTIVE.md`, the two planning scripts.

### D-015 Listening validation design
- References: ngspice renders (make_refs.py's method) of the two accuracy fixtures, clipper and rc2, each driven by six synthetic guitar DI phrases made by `tools/listen/make_di.py` (Karplus-Strong plucked strings, fixed seed): 12 stems. Candidates: the exported plug-in engine's headless renders (`pd_engine_render`) of the same 12. All material is produced by the project, so it is redistributable (A-010); no private references.
- Demos (the part a listener can judge): headless renders through the exported TS-9 and Fuzz Face engines of each DI phrase, and one render per pot with that pot swept from 0 to 1 over 4 s, plus one TS-9 render with a pot jumped at 2 s (zipper or click check). Event files list each render's phrase and automation.
- Because references and candidates agree to about -80 dB or better, the blind pairs are expected to be at chance; the gate's value is in the demo questions (pot tapers, zipper noise, clicks, start-up thump, tone of a fuzz).

## Interfaces

### The `pd` command
Run as the command line in `PD_CLI` (split with `shlex`). Every subcommand writes one JSON object to standard output. Exit codes: 0 success; 2 usage error; 3 not implemented (stub only); 4 invalid input (JSON `{"error": "<message>"}`); 5 toolchain missing; 6 internal failure (exception text in `error`).

| Subcommand | Arguments | Success JSON |
|---|---|---|
| `value parse` | `<text> --unit ohm|F|H|V|A` | `{"input": str, "value": float, "unit": str, "canonical": str}` |
| `controls` | `<schematic>` | `{"pots": [{"name": str, "position": float, "sweep": str}], "switches": [{"name": str, "positions": int, "position": int}]}` |
| `render` | `<schematic> --in <f64le> --out <f64le> [--pot name=v]... [--switch name=i]... [--pot-at seconds:name=v]... [--switch-at seconds:name=i]... [--pot-ramp ms] [--rate R] [--oversample N]` | `{"samples": int, "sample_rate": R, "capped_steps": int}`; input and output are raw little-endian float64 at R Hz (default 48000), one channel; `--pot-ramp` defaults to 0; `capped_steps` is `CompiledCircuit.CappedSteps` |
| `preflight` | `<schematic>` | `{"errors": [Problem], "warnings": [Problem]}`, `Problem = {"code": str, "message": str, "elements": [str]}` |
| `block capture` | `<schematic> --select <name,...> --name <BlockName> --out <dir> [--ports <n1,n2,...>] [--replace-out <file>] [--overwrite]` | `{"file": str, "ports": [{"name": str, "number": int}], "controls": [str], "replaced": str or null}` |
| `export emit` | `<schematic> --out <dir> --name <PluginName> [--oversample N]` | the manifest (below) |
| `export build` | `<dir> [--iplug2 <path>]` | `{"vst3": str}` |
| `bench` | `<schematic> --seconds S --block 128 [--pot-sweep] [--rate R] [--engine csharp|cpp --export-dir <dir>]` | `{"mean_us_per_sample": float, "over_half_fraction": float, "max_block_fraction": float, "blocks": int, "warmup_blocks": int}`: the first 1 s of blocks (`warmup_blocks`) is run but not measured; `blocks` counts measured blocks; `over_half_fraction` is the share of measured blocks whose processing took more than half the block's duration; `max_block_fraction` is reported for information |
| `server-op` | `<op> --args <json>` | the op's result, through the server's own dispatcher, without a socket |
| `serve` | `--port <p>` | starts the editor server on 127.0.0.1:p without opening a browser or an audio device (`--open none --audio None`) and prints one line `URL: <url with token>` when listening; runs until terminated |

### Manifest `export.json`
```
{"name": str, "plugin_id": str, "oversample": int, "iteration_cap": int, "resampling": "linear", "rates": [44100, 48000, 88200, 96000],
 "parameters": [{"id": int, "name": str, "kind": "pot"|"switch", "default": float, "steps": int}],
 "engine_sha256": str, "spiceforge_commit": str, "iplug2_commit": str, "vst3_sdk_tag": str}
```

### Headless harness `pd_engine_render`
Compiled from `harness/pd_engine_render.cpp` and `src/Engine.cpp`: `pd_engine_render --in <f64le> --out <f64le> [--param id=value]... [--param-at seconds:id=value]... [--ramp-ms ms] [--rate R] [--report-capped]` (pot values are wiper positions 0..1, switch values position indices; an unsupported rate exits 4; `--report-capped` prints `{"capped_steps": n}` to standard error); same sample format as `pd render`; `--ramp-ms` defaults to 0 (the plug-in uses 5); the harness starts from the embedded DC state and does not call `Engine::reset()`'s settle, so it matches `pd render`; exit 0 on success. `export emit` also writes `harness/pd_engine_bench.cpp`, used by `pd bench --engine cpp` (S-011).

### Server-op argument and result shapes
| Op | Arguments | Result |
|---|---|---|
| `values.check` | `{"value": str, "unit": "ohm"|"F"|"H"|"V"|"A"}` | `{"ok": true, "canonical": str, "value": float}` or `{"ok": false, "error": str}` (the pedal-designer form; the upstream form keeps working for the editor) |
| `preflight.run` | `{"document": {"schx": str}}` | as `pd preflight` |
| `blocks.capture` | `{"document": {"schx": str}, "select": [str], "name": str, "ports"?: [str], "library"?: str}` | as `pd block capture` |
| `blocks.list` | `{"library"?: str}` | `{"blocks": [{"name": str, "file": str, "ports": [str]}]}` |
| `export.emit` | `{"document": {"schx": str}, "name": str, "out": str}` | the manifest |
| `export.build` | `{"dir": str, "iplug2"?: str}` | as `pd export build` |
`document.schx` is the full text of a `.schx` file. `library` defaults to the `blocks` folder inside SpiceForgeServer's settings folder (S-008).

### Editor test ids (used by T-060 to T-062)
`open-file-input` (the file input behind Open), `schematic-canvas`, `symbol-<ComponentName>` (each symbol's group), `property-<PropertyName>` (each properties-panel field; a refused value sets `aria-invalid="true"`), `preflight-run`, `preflight-panel`, `block-capture`, `export-open`, `export-name`.

### Server ops added
`preflight.run {document}` -> as `pd preflight`; `blocks.capture {document, select, name, ports?}` -> as `pd block capture`; `blocks.list {}` -> `{"blocks": [{"name", "file", "ports"}]}`; `export.emit {document, name, out}` and `export.build {dir}` -> as the CLI. `values.check` accepts RKM (D-005).

## Decision rules (if -> then)

| Fork | Rule |
|---|---|
| `dotnet restore` fails in CI | Retry the job once (transient NuGet errors); if it fails again, halt with BLOCKED.md naming the package. |
| The emitter meets an expression node or method it does not translate | Add a translation for it with a unit test in `PedalDesigner.Export.Tests` (not frozen) and record a deviation; never fall back to calling C#. |
| T-022 parity misses its threshold on a fixture | Look for the first sample that differs by more than 1e-9 relative; if it is a Newton-capped step (`capped_steps` > 0 at that sample) on both engines, record the per-circuit figures and halt at G-005; otherwise it is an emitter defect: fix it. The implementer never changes the threshold. |
| T-010/T-011/T-023 accuracy misses -80 dB | Halt at G-005 with the measured figures; do not change tolerances or oversampling. |
| iPlug2 Linux build fails (S-004 spike) | D-004 rule: DPF fallback, deviation, halt at G-004. |
| pluginval fails | Read the failing test name; fix the plug-in; never lower the strictness level (5) or add skips. |
| Performance budget T-030 or T-031 missed on a runner | Profile with `pd bench`; optimise once; if still missed, halt at G-005 with per-runner figures (relaxing a target is the owner's decision, Rule 14). |
| A preflight check fires on a LiveSPICE example circuit that runs correctly | Treat as a false positive: narrow the condition, add the circuit to the fixture set, record a deviation. |
| Upstream SpiceForge has moved when S-001 runs | Use the pinned commit regardless; record the newer HEAD in EXECUTION_LOG.md. |
| A security scan (`dotnet list package --vulnerable`) reports a vulnerability | High or Critical: upgrade the package within its major version or halt with BLOCKED.md; Medium or Low: record as R-### in reviews/CODE_REVIEW.md. |
| **Default rule** | Choose the most reversible option that does not expand scope, log it in `DEVIATIONS.md` with rationale, and continue, unless it touches frozen tests, security, data integrity, a public interface, research integrity, or (upward) a statement's evidence class, in which case halt and write `BLOCKED.md`. |

### D-016 Reading CI results and amendments during implementation
- CI results: the job writes two check-run annotations from the JUnit file (`scripts/junit_annotations.py`, S-002): `::notice title=passed::<space-separated test ids>` and `::notice title=failed::<ids>`, each with the head SHA. Annotations of a public repository are readable without a token at `https://api.github.com/repos/qualitycoding/pedal-designer/check-runs/<id>/annotations` (check runs listed at `/commits/<sha>/check-runs`). With a token holding `actions:read` the implementer may use `gh run view` or artifacts instead. Polling: `/commits/<sha>/check-runs` at most every 3 minutes (unauthenticated limit: 60 requests an hour), at most 90 minutes per run, then BLOCKED.md; fetch annotations once, after both runs report `completed`; with an authenticated `gh`, `gh api` replaces the unauthenticated calls.
- Scope of the frozen suite (PM-07): a CI step fails when `git ls-files tests` (minus the manifest) differs from the manifest's file list, when any root `pytest.ini`, `pyproject.toml` with `[tool.pytest`, `setup.cfg` with `[tool:pytest]`, `tox.ini` with `[pytest]` or root `conftest.py` exists, or when the JUnit file reports any skipped testcase or fewer than 99 testcases under `tests/`.
- Two invocations (PM2-07): CI runs the frozen suite alone (`pytest tests`, with `PYTEST_ADDOPTS` and `PYTEST_PLUGINS` unset, JUnit `artifacts/junit.xml`) and `tests_extra` in a second invocation (`artifacts/junit-extra.xml`); the scope check counts testcases whose classname starts with exactly `tests.`.
- Accepted red (PM-13, PM2-02, PM2-03): `ci/accepted_red.txt` (not frozen) lists testcase node ids, each with either `owner-step: S-xxx` or `gate: GATE-G-005-rN.md`. `scripts/check_allowed_red.py` reads both JUnit files and fails the job when any failed or errored testcase is not listed (including every `tests_extra` testcase, which carries no T-id), when an `owner-step` entry's step has a `pass` row in EXECUTION_LOG.md or its testcase passed, or when a `gate` entry's record does not exist with Status ANSWERED and response `accept-as-risk`. At S-INTEGRATE only `gate` entries may remain.
- Run attempts (PM-11): every CI result quoted in EXECUTION_LOG.md carries `github.run_attempt`; a pass on an attempt above 1 needs a DEVIATIONS.md entry naming the earlier failures.
- Runner retirement (PM-16): if GitHub announces the retirement of `windows-2022` or `ubuntu-24.04`, the owner may approve an amendment of T-082's allow-list and D-012 (planner-run, 2E.4); the implementer never edits T-082.
- Allowed red: until a test's owning step (plan/TRACEABILITY.md) is reached, it may fail; a step's Done-when names only its own tests. T-070 is red until S-LISTEN. Tests accepted as risks at G-005 stay red and are listed in the pull request.
- Frozen-test amendments: the implementer never edits `tests/` or the manifest. It writes `AMENDMENT_REQUEST.md` (test id, evidence, proposed change) and halts; the planning agent runs the amendment on the generation branch (re-research, re-freeze, cold read, one pre-mortem round, D-###); the implementer then merges the generation branch into the implementation branch and runs `sha256sum -c tests/FROZEN_MANIFEST.sha256`. New tests from reviews go to `tests_extra/` (not frozen, run by CI in the same job) until an amendment freezes them.
