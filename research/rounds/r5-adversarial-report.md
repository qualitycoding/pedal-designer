# R5 adversarial review: pedal-designer claim register (branch gen-20261210T175941Z-pedal-designer)

Reviewer: R5 (fresh context). Date of all accesses: 2026-12-10.
Method: shallow clones of the pinned upstream commits into /tmp/r5 (SpiceForge 73b0f3f, LiveSPICE fork b4403c1, ComputerAlgebra 20634f1 (LiveSPICE's submodule pin), iPlug2 533d99d, vst3sdk v3.8.1_build_84 = 3cdf9ca, NAudio HEAD 18a5be8, pluginval v1.0.4 = ed19c2c, actions/runner-images 1937559). Reading, grep and git only; no third-party code was built or run. ngspice 42 (Ubuntu package 42+ds-3build1) and Python were run only on copies of the SP02 spike script and on scripts of my own in /tmp/r5/work and /tmp/r5/sp02run, /tmp/r5/sp02t. Nothing was pushed.

Summary of verdicts

| Claim | Verdict |
|---|---|
| C-001 | holds |
| C-002 | holds (with caveats) |
| C-003 | holds |
| C-004 | holds |
| C-005 | **weakened**: true as written, but the step lambda is not the whole engine |
| C-006 | holds (locator slightly wrong) |
| C-007 | **weakened**: subcircuit controls collide by name across instances and with top-level controls |
| C-009 | holds, with **new hidden conditions** (VST3 target silently skipped without SDK; GUI optional) |
| C-010 | holds |
| C-011 | holds |
| C-012 | holds (re-run) |
| C-013 | holds (re-run reproduced every number), with a scope caveat |
| C-015 | holds; precise temperature is 21.0245 degC, not 21.02 (floor improves -107 to -122 dB) |
| C-016 | holds (wires and terminal positions re-traced) |
| C-017 | holds |
| C-019 | holds (iteration cap fixed at 8 in the renderer) |
| C-020 | holds (single source, documentation only) |
| C-021 | holds (re-probed); api.github.com is reachable but per-repository gated |
| C-022 | holds as a historical fact; push part corroborated; generalisation is one observation |
| C-023 | holds, with a time-sensitive caveat (VS 2026 labels entering deprecation in December 2026) |
| C-024 | holds (all tags re-resolved) |
| C-025 | holds |
| C-027 | holds; v2.0.0 betas exist; GUI tests need a display or --skip-gui-tests |

---

## C-001 SpiceForge is MIT
**Verdict: holds.**
- /tmp/r5/SpiceForge/LICENSE lines 1-3 "MIT License / Copyright (c) 2026 Mike Oliphant" at 73b0f3f (accessed 2026-12-10). The remote HEAD and master are still 73b0f3f (`git ls-remote`, 2026-12-10), so the pin is current.
- Hidden condition checked: dependencies keep their own licences (CREDITS.md "Dependencies"): LiveSPICE and ComputerAlgebra MIT (LICENSE files read: /tmp/r5/LiveSPICE/LICENSE, /tmp/r5/ComputerAlgebra/LICENSE, both "The MIT License (MIT) Copyright (c) 2013 Dillon Sharlet"); UILayout MPL-2.0 and MonoGame MS-PL only enter through the generic plug-in (C-026); the Inter font is OFL-1.1 (plug-in editor only). The core library `SpiceForge/SpiceForge.csproj` lines 10-12 references only LiveSPICE's Circuit, ComputerAlgebra and Util, not LiveSPICE's `Asio` project. Nothing found that contradicts the claim.

## C-002 Pots and switches are runtime parameters that never trigger a re-solve
**Verdict: holds, with caveats the plan should carry.**
- README.md lines 17-19 ("Pots and switches are fully dynamic under live simulation"); LessonsLearned.md lines 152-154 ("No re-solve, ever"), 176-182, 471-478 (switch contacts as legs; every switch combination in the test circuits agrees with baked to -193 dB).
- Caveats found (not contradictions):
  1. "No re-solve" means no symbolic re-solve. Every pot or switch change still runs `LinearPortReduction.Update` (SpiceForge/LinearPortReduction.cs lines 202-310): a numeric Jacobian evaluation through a second compiled lambda (`CircuitInterpreter.LinearJacobian`, CircuitInterpreter.cs 1068-1075, using `nonlinearEvaluator` built at CircuitInterpreter.cs:172) and a dense Gauss-Jordan inversion over the pot-leg ports, once per block, and every 32 samples during a 5 ms ramp (SchematicProcessor.cs: `SmoothingStep = 32`, `PotSmoothingMilliseconds = 5`).
  2. An unsolvable setting is rejected silently: the circuit keeps its previous coefficients and only a counter records it (LinearPortReduction.cs 312-318; LessonsLearned.md 1424-1425 "nothing reports it to the host").
  3. Dynamic controls are not supported by segment recording and lookup-table black boxes (LessonsLearned.md 339-341).
  4. A bias-shifting switch still pops with the 5 ms ramp (LessonsLearned.md 1420-1421); live controls cost a median 9 %, the Blues Breaker 56-62 % (LessonsLearned.md 122-125).
  5. Changing a component value (as opposed to a pot or switch) needs a full rebuild, which takes "a fraction of a second to a couple of seconds" (SchematicProcessor.cs class summary); the editor's "edit a value and hear it" loop is a rebuild, not a live parameter.
- No numeric limit on the number of live pots or switches in the engine was found; the limit of 16/8 is in the generic plug-in only (C-006).

## C-003 Windows and Linux; .NET 10 server; browser editor; ASIO, JACK or ALSA
**Verdict: holds.**
- Every project targets `net10.0` (e.g. SpiceForge/SpiceForge.csproj:4, SpiceForgeServer.csproj:4). `.github/workflows/build.yml` lines 35-46: matrix `[windows-latest, ubuntu-latest]`, `dotnet-version: 10.0.x`. README.md 20-22 and 31-33 (binaries for x64 Windows and Linux). CREDITS.md: AudioIOSharp drivers "(the internal clock, ASIO and JACK) ... it has since added ALSA"; ALSA appears in SpiceForgeServer/Audio/AudioService.cs (grep). WebUI "no runtime dependencies" (CREDITS.md "npm packages (build only)"; LessonsLearned.md 805-806).
- Note: `ubuntu-latest` is now Ubuntu 26.04 (runner-images README line 22 at 1937559), so SpiceForge's own CI no longer runs on 24.04; pin labels in the fork.

## C-004 No C++ emitter
**Verdict: holds.** LessonsLearned.md lines 1400-1401 ("Gauss-Seidel, other black-box solvers and the C++ emitter haven't been started"). No `.cpp`/`.h` file outside Dependencies, and no `.cs` file containing `#include`, `.cpp` or `C++` (grep at 73b0f3f). Remote HEAD unchanged since 73b0f3f (2026-12-10), so no emitter has appeared upstream.

## C-005 One LINQ lambda per timestep, live coefficients from runtime arrays, tree reachable
**Verdict: weakened.** Every literal statement is true, but the conclusion the plan draws from it (translate `LastStepForTesting` to C++ and you have the engine) is not.

What the claim gets right (CompiledCircuit.cs at 73b0f3f):
- `delegate int StepFunction(double time, double input, double inputPrevious, double[][] history, double[] y)` (line 17); built in `Emitter.Build` (211-266); `LastStepForTesting = lambda` (264); the property is `internal static` (75), reachable from `SpiceForge.Validate` through `InternalsVisibleTo` (SpiceForge.csproj:16), so a fork can reach it trivially. Note it is a single static, overwritten by every compile (not per circuit, not thread-safe).

Node and call inventory of the tree (my grep of CompiledCircuit.cs, plus ComputerAlgebra LinqCompiler at 20634f1):
- Arithmetic and control nodes: Add, Subtract, Multiply, Divide, Negate, Not, And/AndAlso, Or/OrElse, Equal, Less/Greater(-Equal), Assign, AndAssign, PreIncrementAssign, Condition, IfThen, Block (with variables), Convert, ArrayIndex/ArrayAccess, Constant; the Newton loop is `CodeGen.DoWhile`, emitted as Label/Goto/IfThen (ComputerAlgebra/LinqCompiler/CodeGen.cs 447-468), and the return is a Label with a default value (CodeGen.cs `Build<T>`). All translate directly to C++ (goto or do/while).
- Method calls: `Math.Abs`, `Math.Log`, `Math.Min(int,int)` (CompiledCircuit.cs 170-171, 671); the nonlinear device terms compile to `ComputerAlgebra.LinqCompiler.StandardMath` static methods (StandardMath.cs: Exp, Ln, Sqrt, Pow, Sin, ArcTan, Abs, Sign, Min, Max, If ...). LiveSPICE's device models use only Call.Exp, Ln, If, Abs, Min, Sign, ArcTan, Sin (grep of LiveSPICE/Circuit), so every call maps to <cmath>. Caveat: `Module.Compile` (Module.cs 103-117) would compile any function not found in StandardMath to a fresh delegate (`d.Method`, a dynamic method with no name to translate); none occurs in the stock models, but the translator must refuse such a call rather than mis-emit it.
- `StandardMath.If(bool,double,double)` is a method call, so both branches are evaluated eagerly (LinExpm1's `Exp(x)` is still computed past the knee, Component.cs 234-243). A C++ ternary gives the same value; the translation must not rely on `-ffast-math` (inf in the discarded branch).
- `CircuitInterpreter.SolveLinearStep` (a C# routine, CircuitInterpreter.cs:500) is called for Newton systems larger than `InlineSolveLimit = 8` (CircuitInterpreter.cs:467; CompiledCircuit.cs 518, 629-631). The Big Muff has 10 ports (LessonsLearned.md 469), so this routine must be ported too.
- `CallSegment(ISegmentSolver, Segment, ...)` (CompiledCircuit.cs 820, 850-853) appears only in black-box mode; refuse it in the exporter.
- ConstantExpressions hold object references, not just numbers: live coefficient arrays (`LiveArray`, 357-366: `r.Zr`, `r.Qzr`, `r.CPr`, `r.Czr`, `r.TermGain`, `r.FreeGain`, `plan.ParameterValues`, ...) and scratch arrays (`augmented`, `stepSolution`, `groups`, `groupRows`, 490-494). The translator must map each by reference identity to a C++ array and export its contents.
- ParameterExpression names include ComputerAlgebra anonymous names such as `"!12"` (CodeGen.cs 474) and symbol names such as `pot:X1.Treble`; they must be sanitised.

What lies outside the tree and must also exist in C++ (this is the weakening):
1. `LinearPortReduction.Update` (LinearPortReduction.cs 202-310) and its helpers (`Through`, `Keep`, `Fold`, the learned sparsity masks), which rewrite the live arrays whenever a pot or switch moves, plus the Jacobian of the linear terms at the new parameters, which comes from a second compiled lambda (`ExpressionEvaluator`, ExpressionEvaluator.cs 14-31; created at CircuitInterpreter.cs:172), not from `LastStepForTesting`. Without these, the exported plug-in can only have fixed pots.
2. The per-step driver: time accumulation, history rotation and output copy (CompiledCircuit.cs 135-164).
3. The oversampler (`LinearOversampler` or `SincOversampler`, Oversampler.cs).
4. The initial state: the DC operating point solved by the extractor to 1e-12 (LessonsLearned.md 697-699) must be exported as the initial `history`/`y`.
5. The control layer in `SchematicProcessor`: pot taper (`PotParameter.ValueAt` -> `VariableResistor.AdjustWipe`, which also clamps to [1e-3, 1-1e-3], VariableResistor.cs 88-90), 5 ms pot ramps, switch ramps that sweep each contact 1 GOhm to 1 Ohm on a log scale (SchematicProcessorOptions summary), ganging by group, and Speaker V0dBFS scaling.
- Numerical caveat: bit-identity between the .NET JIT and a C++ compiler is not something to promise. RyuJIT does not contract to FMA; GCC/Clang may when FMA is enabled by `-march`, and libm `exp`/`log` can differ in the last bit between runtimes. LessonsLearned.md 58-60 and 77-80 show roundoff-sized changes moving sensitive circuits (Orange Squeezer, Rat at 0.5 input: -10 dB) far apart. C++-vs-C# acceptance tests need a noise control and tolerance, not bit-equality, on sensitive circuits.

Corrected statement: "SpiceForge's compiled engine builds one System.Linq.Expressions lambda per timestep (reachable via the internal static `CompiledCircuit.LastStepForTesting`). The tree uses only arithmetic, branches, a goto-based loop, array access and calls to Math/StandardMath, plus `CircuitInterpreter.SolveLinearStep` for Newton systems above 8 unknowns, so it is mechanically translatable to C++. It is not the whole engine: live pots and switches also need `LinearPortReduction.Update` and a second compiled lambda (the linear-term Jacobian evaluator), and the plug-in also needs the step driver, the oversampler, the exported DC initial state and the control taper/ramp logic of `SchematicProcessor`."

## C-006 Generic plug-in with 16 pot and 8 switch parameters
**Verdict: holds.** LessonsLearned.md 1350-1358. The constants are in SpiceForgePlugin/SpiceForgePlugin/SpiceForgePlugin.cs lines 63-64 (`PotCount = 16`, `SwitchCount = 8`) and line 155 (`Name = "Pot " + (i + 1)`), not in SpiceForgeEditor.cs as the register's locator says (the editor has `ControlsPerRow = 8`, line 18). Also relevant: the plug-in defaults to 4x, cap 32, sinc (SpiceForgePlugin.cs 55-58, 275) and cannot report its 40-sample sinc latency (LessonsLearned.md 1426-1429).

## C-007 Subcircuits; SpiceForge sets pots and switches inside them by name or group
**Verdict: weakened.**
- True parts: Circuit is a Component whose terminals are its Port components (LiveSPICE Circuit/Circuit.cs 12-31); Port is an ideal conductor between inner and external terminal (Components/Port.cs 9-33); SpiceForge replaces pots and switches recursively, "including inside subcircuits" (DynamicPots.cs 97-125; DynamicSwitches.cs 124); CircuitLoader.SetPots/SetSwitches recurse (CircuitLoader.cs 104-160).
- Hidden conditions found:
  1. **Name collisions across instances.** The parameter name is prefixed (`prefix + pot.Name`, e.g. `X1.Treble`, DynamicPots.cs:124), but matching also accepts the unprefixed component name and the group (`Matches`, DynamicPots.cs 80-84). LiveSPICE's own test "Subcircuit Tone Stacks.schx" has two instances that each contain pots named `Treble` and `Mid`. So:
     - at load, `CircuitLoader.SetPots` matches only the unprefixed component name or group (CircuitLoader.cs 112-114), so a saved position for `Treble` sets every instance's Treble, and there is no way to set one instance at load;
     - at run time, `SchematicProcessor` lists ungrouped subcircuit pots under their prefixed names (SchematicProcessor.cs 255-263), which do address one instance. But a top-level pot named `Treble` would also drive every inner `Treble` (it matches `Component.Name`), producing overlapping controls;
     - a group defined inside a captured block gangs across all instances of that block (groups are global strings; switches use one `groups` dictionary for the whole circuit, DynamicSwitches.cs 102-124).
  2. **No "exposed control" concept.** LiveSPICE has no property that promotes a subcircuit's pot to a parent-level control or renames it. Exposure is only implicit, via the prefixed name. Block capture must add its own naming and aliasing (for example, unique instance names plus no groups inside blocks, or rewritten groups per instance).
  3. **Subcircuits are embedded snapshots.** A subcircuit component carries its contents inline (WebSocketApi.md line 105, "embedded contents of a subcircuit component"; the .schx shows the inner components with `ConnectedTo` nets). Editing the source block later does not update placed instances.
  4. LiveSPICE's SPICE netlist import does not support `.SUBCKT` (Circuit/Spice/Statements.cs line 38, commented out), so vendor subcircuit macromodels cannot be imported as subcircuits.
- Corrected statement: "LiveSPICE supports subcircuits (a Circuit is a Component, Ports are its terminals, contents are embedded per instance). SpiceForge makes pots and switches inside subcircuits live and names them `Instance.Name` for the processor, but name and group matching also accept unqualified names: repeated blocks with the same inner pot names collide at load time and with same-named top-level pots, and groups gang across instances. Block capture needs its own unique naming and group rewriting."

## C-009 iPlug2 at 533d99d builds VST3 on Linux (X11) with CMake, has Linux CI; VST3 editor needs host IRunLoop
**Verdict: holds, with new hidden conditions.**
- Documentation/cmake.md 386-392 (VST3 for macOS, Windows, Linux) and 682-697 (X11, NanoVG/GL3, pkg-config libraries, "VST3 editors need the host to provide a Linux `IRunLoop`", "Native Wayland is not supported; editors run through XWayland"). README.md:17 lists Linux (X11) as an official minimum target. IPlug/VST3/IPlugVST3_View.h 478-482 prints "The VST3 host must provide IRunLoop for the Linux editor"; IPlugVST3_Timer.h 35-38. CI: .github/workflows/cmake-ci.yml job `linux-ninja` (from about line 925) with matrix runners ubuntu-22.04, ubuntu-24.04, ubuntu-22.04-arm and clang sanitizers; it builds `--preset linux-ninja` including `-vst3` targets (lines 1036-1050).
- Is a GUI required? **No.** `iplug_add_plugin(... UI <IGRAPHICS|WEBVIEW|NONE>)` (Scripts/cmake/IPlugPlugin.cmake:22; cmake.md:381). With UI NONE the host shows its generic parameter UI and the IRunLoop and X11/GL dependencies of the editor drop out. With IGRAPHICS on Linux, IGraphics.cmake 87-88 needs X11 (xcb) and OpenGL; the CI installs libgtk-3-dev, libfreetype-dev, libfontconfig-dev, libgl-dev, libx11-dev, libx11-xcb-dev, libxcb1-dev and friends (cmake-ci.yml 975-998); APP.cmake 131-137 needs gtk+-3.0, freetype2 and alsa for the standalone app only.
- **New hidden condition 1: missing SDK = silent skip.** If the VST3 SDK is absent or incomplete, VST3.cmake prints a STATUS message only ("VST3 SDK is missing or incomplete ... VST3 targets will not be available", line 84) and defines a stub so the VST3 target is skipped. A CI job can go green without producing a VST3. The plan's CI must assert that the `.vst3` bundle exists (and, on Linux, `Contents/x86_64-linux/<name>.so`, VST3.cmake 200-215).
- **New hidden condition 2: SDK version is unpinned upstream.** `download-vst3-sdk.sh` defaults to `TAG="master"` (lines 7-10), and iPlug2's CI cache key hashes only the download scripts (cmake-ci.yml:1016). Today master = v3.8.1_build_84 = 3cdf9ca (`git ls-remote`, 2026-12-10), so the plan's pin matches what iPlug2 is currently tested with, but the plan must pass the tag explicitly (`./download-vst3-sdk.sh v3.8.1_build_84`).
- No open-issue list could be read (iplug2.github.io is blocked and GitHub issues need the API, which is gated); one web search found nothing specific. Recorded as "could not check" for open issues.

## C-010 iPlug2 licence is zlib-style (not MIT)
**Verdict: holds.** /tmp/r5/iPlug2/LICENSE.txt lines 1-30 (zlib wording, third-party list: WDL zlib-like, NanoVG zlib, NanoSVG zlib, MetalNanoVG MIT, RTAudio MIT, RTMidi MIT; Skia BSD optional). The WebView library is MIT (end of LICENSE.txt). Other bundled code not in that list: `Dependencies/IGraphics/yoga` (has its own LICENSE, MIT per upstream; not opened in full) and `STB` (public domain/MIT). On Windows, IGraphics prebuilt libraries come from an iPlug2 release zip (Dependencies/download-prebuilt-libs.sh line ~29, `releases/download/v1.0.0-beta/IPLUG2_DEPS_WIN.zip`). If the plug-in uses NanoVG with freetype from that zip, FreeType's FTL credit clause applies. With UI NONE this does not arise. The owner's document's "MIT" is contradicted, as already recorded.

## C-011 VST3 SDK v3.8.1_build_84 is MIT
**Verdict: holds.** /tmp/r5/vst3sdk/LICENSE.txt lines 1-5 (MIT, Copyright (c) 2026 Steinberg); README.md lines 243-251 ("VST 3 SDK is under MIT license ... GPLv3 and the Steinberg proprietary license is no longer available"). The tag resolves to 3cdf9ca, which is also master. Trademark: README.md 255-279 says using the "VST" name or logo is optional, and if used must follow Steinberg's rules. The plan's naming of exported plug-ins ("VST3 plug-in") is descriptive. If it shows the VST logo, it must follow those rules. Submodule pins: base fcf9da0, pluginterfaces 4f547e8, public.sdk 586dc5e (their own LICENSE files were not opened; the superproject README covers them).

## C-012 ngspice 42 batch transient with PWL and wrdata
**Verdict: holds.** `dpkg -s ngspice`: Version 42+ds-3build1. I re-ran SP02's make_refs.py in /tmp/r5/sp02run: both decks ran, exit 0, in 11.6 s. Licence: /usr/share/doc/ngspice/copyright line 16-18 "Files: * License: BSD-3-clause" (round 1 listed it as unknown; it is now known).

## C-013 Own-code BDF2+Newton agrees with the ngspice reference to -107/-117 dB at 8x; references are factor-specific
**Verdict: holds (reproduced exactly), with scope caveats.**
- Re-run output (/tmp/r5/sp02run): clipper F4 -58.12, F8 -107.08, F16 -64.13; rc2 F4 -62.06, F8 -116.75, F16 -68.05. These are identical to research/spikes/sp02-reference-pipeline/errors.json.
- Assumptions checked against SpiceForge:
  - Integration: LiveSPICE discretises with BDF2 (`IntegrationMethod.BackwardDifferenceFormula2`, Circuit/Simulation/TransientSolution.cs:133; formula in ComputerAlgebra/Extensions/DSolve.cs 82-87). SpiceForge keeps LiveSPICE's equations (LessonsLearned.md 5-10). LiveSPICE uses BDF2 from the first step, with history at the initial condition, where SP02's own code uses one backward-Euler step first. This makes no difference after the 10 ms skip.
  - VT: Component.cs:64 `VT = 25.35e-3 V`; SpiceForge does not replace device models.
  - Newton: SpiceForge uses LiveSPICE's stopping rule |dv| < 1e-4|v| + 1e-6 (CircuitInterpreter.cs 893-895), an extrapolated start with one restart after 3 iterations (873, 1325), and pnjlim-style junction limiting with critical value 30 by default (1306; LessonsLearned.md 744-765). The cap is 8 in SchematicProcessorOptions (SchematicProcessor.cs:33) and in the renderer (`const int Iterations = 8`, SpiceForgeRenderer/Program.cs:19), and 32 in the plug-in.
  - **Would a capped Newton exceed -80 dB on the clipper at 1 V?** No. I simulated SpiceForge's stopping rule, the extrapolated start with restart, a pnjlim-style limit at x=30 and caps of 8 and 32 on the SP02 input (/tmp/r5/work/newton_cap.py), against a fully converged solve: -178.1 dB, 0 capped steps, 1.04 iterations per step on average at both caps. The junction argument peaks at about 22 (0.565 V / 25.35 mV), below the critical value of 30, so limiting never acts. This is my model of SpiceForge's rule, not SpiceForge itself.
  - Diode orientation and scaling: checked under C-016; both Input and Speaker have V0dBFS = 1 V in the two test circuits.
- Scope caveats (new):
  1. The diode clipper is memoryless, so its -107 dB tests the algebraic solve and the averaging operator, not BDF2. The RC2 circuit tests BDF2 but is linear. **Neither reference tests a nonlinear circuit with memory.** For that case C-014's own figure is -82 dB at 8x (diode clipper with 10 nF), only 2 dB inside a -80 dB gate. A -80 dB gate on real pedals with capacitors around diodes or transistors would be consumed by BDF2 discretisation error, not by bugs. Such references must be built at the engine's step with the engine's discretisation, or the gate must be looser per circuit.
  2. The reference is specific to LinearOversampler at a given F. The plug-in default (sinc, 4x, cap 32) and the renderer default (linear, 8x, cap 8) differ, so every reference must record the resampling, F and cap it was built for.

## C-015 LiveSPICE diode model and VT; ngspice needs TEMP=TNOM about 21.02 degC
**Verdict: holds, with a sharper constant.**
- Diode.cs 35-51: `i = IS * LinExpm1(Vac / (n * VT))`; Component.cs 234-243: `LinExpm1` = `If(x < 50, exp(x) - 1, e^50 x + intercept)`; Component.cs:64 VT = 25.35 mV.
- Exact matching temperature with ngspice's constants (k = 1.380649e-23, q = 1.602176634e-19): 25.35e-3 q/k - 273.15 = **21.0245 degC**. An ngspice operating-point check at 0.5 V with TEMP=TNOM=21.02 gives 3.682146e-4 A, against 3.681002e-4 A from the LiveSPICE formula, a relative difference of 3.1e-4, almost all of it from the 0.005 degC rounding. Re-running SP02 with 21.0255 (/tmp/r5/sp02t) improved the clipper F8 agreement from -107.08 to **-121.74 dB** (RC2 unchanged). Corrected statement: "TEMP=TNOM = 21.0245 degC".
- Hidden conditions for the wider plan: LiveSPICE diodes have no RS, CJO or TT, so ngspice models for library parts must be stripped to IS and N. LiveSPICE BJTs are Ebers-Moll with `LinExpm1(Vbe/VT)` and no Early effect (BipolarJunctionTransistor.cs 74-78), so ngspice references for transistor circuits need an equivalent stripped Gummel-Poon card (VAF/VAR infinite, no RB, RE, RC or capacitances) and n=1.

## C-016 Topologies of the two LiveSPICE test schematics
**Verdict: holds (re-traced independently).**
- Terminal positions from TwoTerminal (BaseComponents.cs 84-85: Anode at local (0,20), Cathode at (0,-20)), Symbol.MapToGlobal (Schematic/Symbol.cs 54-64: y negated unless flipped, then rotated) and Diode.LayoutSymbol (Diode.cs 53-58).
- Floating Diode Clipper: Input V1 at (-100,50), Anode (+) at (-100,30), joined to R1; Cathode at (-100,70), on the wire to GND1. R1 (-70,0)-(-30,0) to node A. D1 at (0,50): Anode (0,30) = A, Cathode (0,70) = B. D2 rotated -2 at (50,50): Anode (50,70) = B, Cathode (50,30) = A, so the pair is antiparallel. R2 (-70,100)-(-30,100) runs from ground to B. Speaker O1 Anode (100,30) = A, Cathode to GND2; Impedance infinite; Input and Speaker V0dBFS = 1 V; IS = 1 pA, n = 1. The polarity is non-inverting.
- Passive 2ndOrder Lowpass RC: V1 (default V0dBFS 1 V) to R1 100 Ohm to n1 (C1 10 uF to ground) to R2 100 Ohm to out (C2 10 uF to ground; Speaker). Matches the claim.
- New fact: Speaker V0dBFS varies across LiveSPICE's test set (1 V x17, 100 V x6, 15 V x2, 9/30/40/50 V x1 each; Input is always 1 V). References for other circuits must divide by the Speaker's V0dBFS.

## C-017 LinearOversampler semantics
**Verdict: holds.** Oversampler.cs 35-79: the input is accumulated (`input += delta`, with `delta = (sample - input)/F`, carried across samples, starting at 0), and the output is the sum of each sample's F steps times 1/F. `CompiledCircuit` defaults to it (CompiledCircuit.cs:90); `SchematicProcessor` swaps in `SincOversampler` when `Resampling.Sinc` (SchematicProcessor.cs 248-250). The interpolation is accumulated, not computed per step from the two samples, so it differs from the formula by roundoff (LessonsLearned.md 628-631). This is negligible against ngspice, but a C++ port should copy the accumulation to keep bit-level agreement with C#.

## C-019 SpiceForgeRenderer options
**Verdict: holds.** SpiceForgeRenderer/Program.cs 11-16, 34-94 and usage line 293: --engine, --static-pots, --pot, --switch, --switch-at, --pot-at, --pot-ramp, --oversample, --resampling, --switch-ramp. Hidden conditions: the iteration cap is a constant 8 (line 19); `--resampling sinc` and `--pot-at`/`--switch-at` need the compiled engine with dynamic controls (lines 102-105). Input is read with NAudio `WaveFileReader` (line 110; cross-platform WAV only, no MP3 or FLAC). Output is IEEE float WAV (line 194), so quantisation is far below -80 dB.

## C-020 circuit.check
**Verdict: holds (single source).** WebSocketApi.md 386-401: builds via `Schematic.Build` without solving; duplicate names and unresolved types are errors, unconnected terminals and deprecated components are warnings. Corroborated by LessonsLearned.md 791-796: LiveSPICE renames duplicates on load, so the check looks at the document's own names; and `Quantity.Parse("banana")` parses as a symbol, so value errors only appear at solve unless `values.check` is used. The plan's pre-flight checks should call `values.check` as well as `circuit.check`.

## C-021 Sandbox reachability
**Verdict: holds (re-probed 2026-12-10 with curl -m 10).** pypi.org/simple 200, registry.npmjs.org 200, api.github.com 200, archive.ubuntu.com Release 200; www.nuget.org, api.nuget.org, dotnet.microsoft.com, sourceforge.net, ngspice.sourceforge.io, www.steinberg.net, iplug2.github.io and cdn.jsdelivr.net were refused by the proxy (HTTP 403 connect_rejected). git over github.com works (all clones above). `dotnet --version` gives 10.0.115. Nuance: api.github.com is reachable, but repository endpoints are gated per repository: `repos/Tracktion/pluginval/releases` returned 403 "GitHub access to this repository is not enabled for this session". Do not plan on reading arbitrary repositories' API data from the sandbox.

## C-022 Build refused; workflow push possible
**Verdict: holds as a record of the session; corroborated in part.** `git ls-remote` shows `refs/heads/probe/workflow-scope` (edddb19) on qualitycoding/pedal-designer, which corroborates the workflow-file push. The refusal is one classifier decision on a combined "init submodules + dotnet build" command (lessons/L-20261210T182000Z-third-party-build-refused.md). As the brief required, I did not re-test it. "Cannot be built in the sandbox" is a sound planning assumption, but it rests on one observation.

## C-023 Runner labels; windows-2025 has VS 2026; iPlug2 CI uses windows-2022
**Verdict: holds, with a time-sensitive caveat.** runner-images README at 1937559 lines 22-36: `ubuntu-24.04`, `windows-2022`; `windows-latest`/`windows-2025`/`windows-2025-vs2026` map to the Windows Server 2025 VS 2026 image (Windows2025-VS2026-Readme.md line 222: VS Enterprise 2026 18.12). Every Windows readme carries the announcement "Visual Studio 2027 are now available; Visual Studio 2026 labels begin deprecation in December" (issue actions/runner-images#15373; Windows2022-Readme.md line 3). `windows-2022` has VS 2022 17.14 (Windows2022-Readme.md line 232), which matches iPlug2's `windows-vs2022` preset (cmake-ci.yml lines ~305-372). Pin `windows-2022` for the C++ plug-in build. `windows-2025`/`windows-latest` may move to VS 2027, which a VS-2022 generator preset would not find. `ubuntu-latest` is 26.04 at this commit.

## C-024 Action and pluginval tag commits
**Verdict: holds.** `git ls-remote` (2026-12-10): actions/checkout v7.0.1 3d3c42e5; actions/setup-dotnet v6.1.0 0f4a354d; actions/setup-node v7.2.0 8fccf151; actions/upload-artifact v7.0.2 cf430e03; actions/cache v6.1.0 55cc8345; Tracktion/pluginval v1.0.4 tag object c6dfeaea, peeled commit ed19c2c1. All match.

## C-025 NAudio ASIO carries no ASIO SDK obligation
**Verdict: holds.** NAudio LICENSE (MIT, "Copyright 2008-2026 Mark Heath"); src/NAudio.Asio/README.md License section: "MIT. ASIO is a trademark of Steinberg ... this package is a driver-consumer only; you are responsible for any agreement required to redistribute the ASIO SDK in your own shipping product". `AsioDriverVTable` in src/NAudio.Asio/AsioDriver.cs lines 18, 36, 424 (own COM vtable). No Steinberg SDK files in src/NAudio.Asio (grep for "Steinberg" finds only the README). SpiceForge reaches NAudio.Asio through AudioIOSharp (CREDITS.md) and does not reference the LiveSPICE fork's own `Asio` project.

## C-027 pluginval v1.0.4
**Verdict: holds, with additions.** pluginval at v1.0.4 (ed19c2c): Source/CommandLine.cpp:147 (`--strictness-level`, 1-10, default 5), :165 (`--timeout-ms`, default 30000), :98 (`ValidationType::inProcess` for command-line validation). v1.0.4 is the newest non-prerelease tag, but `v2.0.0-beta1..beta3` tags exist (`git ls-remote --tags`), so "latest stable" is correct and "latest" is not. Releases metadata could not be read (API gated). New: GUI tests open windows; on headless Linux CI use `--skip-gui-tests` (CommandLine.cpp:279, 374-376) or run under xvfb (iPlug2's own CI installs xvfb, cmake-ci.yml:979). `--vst3validator` can add Steinberg's validator (CommandLine.cpp ~384), though iPlug2's download script builds it only with the `build-validator` argument (download-vst3-sdk.sh 23-37).

## C-008 (not load-bearing, spot-checked)
Holds: Quantity.cs `ParsePrefix` (lines 48-64) accepts a prefix only as the last character after a digit or space.

---

## New load-bearing facts the plan must know

1. **The exported C++ engine needs more than the step lambda (C-005).** Port `LinearPortReduction.Update` plus the linear-Jacobian evaluator (a second LINQ lambda), `SolveLinearStep` (for more than 8 Newton unknowns), the step driver, the oversampler, the DC initial state, and SchematicProcessor's taper, ramp and ganging. Otherwise pots in exported plug-ins are fixed.
2. **C++ vs C# acceptance must be tolerance-based with a noise control.** FMA contraction and libm differences break bit-identity, and sensitive circuits amplify roundoff (LessonsLearned.md 58-60, 77-80).
3. **iPlug2 skips VST3 targets silently when the SDK is missing** (VST3.cmake:84). CI must assert that the bundle and its `x86_64-linux/*.so` (Linux) or `x86_64-win/*.vst3` (Windows) exist. Pass the SDK tag explicitly; `download-vst3-sdk.sh` defaults to master.
4. **Exported plug-ins can use `UI NONE`**, which avoids the Linux IRunLoop, X11 and GL editor dependencies and the FreeType credit question. With IGRAPHICS, Linux needs X11/xcb, GL, GTK3, freetype and fontconfig development packages, and the editor runs only under XWayland on Wayland.
5. **Block capture must solve control naming (C-007).** Inner pot names collide across instances at load, with top-level pots at run time, and groups gang across instances. LiveSPICE has no control-promotion concept, and subcircuit contents are embedded snapshots.
6. **The accuracy references cover only memoryless and linear circuits.** For nonlinear circuits with memory, BDF2 error at 8x is about -82 dB (C-014), so a -80 dB gate is not meaningful there unless the reference reproduces the engine's step. Record F, resampling and cap per reference. Use TEMP=TNOM=21.0245 degC. Strip ngspice device cards to LiveSPICE's models (diodes IS/N only; BJTs Ebers-Moll, n=1, no Early effect). Divide by the Speaker's V0dBFS, which ranges from 1 to 100 V in LiveSPICE's tests.
7. **Defaults differ by entry point:** renderer linear/8x/cap 8 (cap not configurable), SchematicProcessor linear/8x/cap 8, plug-in sinc/4x/cap 32 with unreported 40-sample latency. Whatever the exported plug-in uses must be what the references and the in-app preview use.
8. **Pre-flight should call `values.check` as well as `circuit.check`**: `Quantity.Parse` accepts arbitrary symbols, which only fail at solve.
9. **CI runner labels are moving:** pin `windows-2022` (VS 2022 17.14, which iPlug2's preset expects) and `ubuntu-24.04`. `windows-latest`/`windows-2025` are VS 2026 images entering deprecation in favour of VS 2027 from December 2026. `ubuntu-latest` is 26.04.
10. **pluginval on headless Linux** needs `--skip-gui-tests` or xvfb. pluginval 2.0.0 is in beta.
11. **ngspice licence is BSD-3-Clause** (Debian copyright), which resolves round 1's "unknown".

## Sources checked

| URL | Accessed | Outcome | Reason | Licence (where seen) |
|---|---|---|---|---|
| https://github.com/qualitycoding/pedal-designer (branch gen-20261210T175941Z-pedal-designer @2b29b5e: research/claims.json, rounds/round-1.md, spikes/sp01, sp02, lessons/) | 2026-12-10 | used | material under review; spikes re-run | not read |
| https://github.com/mikeoliphant/SpiceForge @73b0f3f (LICENSE, README.md, CREDITS.md, DesignDocs/LessonsLearned.md, WebSocketApi.md, UISpec.md, SpiceForge/CompiledCircuit.cs, CircuitInterpreter.cs, LinearPortReduction.cs, ExpressionEvaluator.cs, Oversampler.cs, SchematicProcessor.cs, DynamicPots.cs, DynamicSwitches.cs, CircuitLoader.cs, SpiceForge.csproj, SpiceForgeRenderer/Program.cs, SpiceForgePlugin/SpiceForgePlugin/SpiceForgePlugin.cs, SpiceForgeEditor.cs, .github/workflows/build.yml) | 2026-12-10 | used | C-001 to C-007, C-017, C-019, C-020; C-005 analysis | MIT (LICENSE) |
| https://github.com/mikeoliphant/LiveSPICE @b4403c1 (LICENSE, Circuit/Circuit.cs, Components/Port.cs, Diode.cs, BaseComponents.cs, Input.cs, Speaker.cs, VariableResistor.cs, BipolarJunctionTransistor.cs, Component.cs, Utils/Quantity.cs, Schematic/Symbol.cs, Simulation/TransientSolution.cs, Spice/Statements.cs, Tests/Circuits/*.schx) | 2026-12-10 | used | C-007, C-008, C-013, C-015, C-016 | MIT (LICENSE) |
| https://github.com/dsharlet/ComputerAlgebra @20634f1 (LICENSE, LinqCompiler/CodeGen.cs, CompileExpression.cs, Module.cs, StandardMath.cs, Extensions/DSolve.cs) | 2026-12-10 | used | C-005 node and call inventory; BDF2 formula | MIT (LICENSE) |
| https://github.com/iPlug2/iPlug2 @533d99d (LICENSE.txt, README.md, Documentation/cmake.md, Scripts/cmake/VST3.cmake, IGraphics.cmake, APP.cmake, IPlugPlugin.cmake, IPlug/VST3/IPlugVST3_View.h, IPlugVST3_Timer.h, Dependencies/IPlug/download-*.sh, Dependencies/download-prebuilt-libs.sh, .github/workflows/cmake-ci.yml) | 2026-12-10 | used | C-009, C-010, C-023 | zlib-style (LICENSE.txt); WebView MIT |
| https://github.com/steinbergmedia/vst3sdk tag v3.8.1_build_84 = 3cdf9ca (LICENSE.txt, README.md, .gitmodules) | 2026-12-10 | used | C-011; master equals the tag | MIT (LICENSE.txt) |
| https://github.com/naudio/NAudio HEAD 18a5be8 (LICENSE, src/NAudio.Asio/README.md, AsioDriver.cs) | 2026-12-10 | used | C-025 | MIT (LICENSE) |
| https://github.com/Tracktion/pluginval tag v1.0.4 = ed19c2c (Source/CommandLine.cpp, Validator.cpp, CMakeLists.txt) and tag list | 2026-12-10 | used | C-027, C-024 | not read (GPL-3.0 per upstream, not verified here) |
| https://api.github.com/repos/Tracktion/pluginval/releases | 2026-12-10 | unreachable | per-repository API gating (403) | n/a |
| https://github.com/actions/runner-images @1937559 (README.md, images/windows/*Readme.md) | 2026-12-10 | used | C-023; VS 2027 announcement | not read |
| git ls-remote of actions/checkout, setup-dotnet, setup-node, upload-artifact, cache | 2026-12-10 | used | C-024 | n/a |
| git ls-remote of mikeoliphant/SpiceForge, mikeoliphant/LiveSPICE, iPlug2/iPlug2, steinbergmedia/vst3sdk, qualitycoding/pedal-designer | 2026-12-10 | used | pins still current; probe branch exists (C-022) | n/a |
| Ubuntu package ngspice 42+ds-3build1 (/usr/share/doc/ngspice/copyright, `ngspice -v`, `dpkg -s`) | 2026-12-10 | used | C-012, ngspice licence | BSD-3-Clause (copyright file) |
| Local ngspice runs: SP02 re-run (/tmp/r5/sp02run), SP02 at 21.0255 degC (/tmp/r5/sp02t), VT operating-point check (/tmp/r5/work/vt) | 2026-12-10 | used | C-013, C-015 | n/a |
| Own model /tmp/r5/work/newton_cap.py (SpiceForge-like stopping rule, cap 8/32) | 2026-12-10 | used | capped-Newton question for C-013 | n/a |
| Host probes with curl -m 10: nuget.org, api.nuget.org, dotnet.microsoft.com, sourceforge.net, ngspice.sourceforge.io, steinberg.net, iplug2.github.io, cdn.jsdelivr.net (refused); pypi.org, registry.npmjs.org, api.github.com, archive.ubuntu.com (200) | 2026-12-10 | used | C-021 | n/a |
| WebSearch "iPlug2 Linux VST3 support issue" (results: iplug2.discourse.group, discourse.ardour.org, kvraudio.com, forums.steinberg.net and others) | 2026-12-10 | not relevant | no iPlug2-specific Linux VST3 defect found; pages not opened | n/a |
