# Pedal Designer

Pedal Designer is a guitar-pedal circuit designer with live audio simulation, reusable circuit blocks and VST3 plug-in export.

## What this fork adds

Each behaviour below names the test that shows it. The frozen suite is in `tests/` (run by CI as `pytest tests`); the extra tests are in `tests_extra/`.

- **Value entry in RKM and SI forms.** `4k7`, `2M2`, `4R7`, `100n` and `4.7k` are all accepted in a component's properties and shown in canonical form such as 4.7 kΩ. Malformed, wrong-unit, negative and non-finite entries are refused with a message. Shown by T-001, T-002, T-003, T-050 and, in the editor, T-060.
- **Pre-flight checks.** A design is checked before it is simulated or exported: a missing ground, a missing input or output, a node with no DC path, a shorted supply, an unconnected terminal and a component value that is not a number each give a stable code and a plain-English message (T-013 to T-019, T-044). Circuits that LiveSPICE simulates correctly report no errors (T-012). The editor lists them in a panel that selects the components involved (T-051, T-061). A two-second cost check also warns when the solver hits its iteration limit (`NEWTON_CAPPED`) or the design costs more than a quarter of a core (`OVER_BUDGET`); its two thresholds are tested on constructed results in `PedalDesigner.Export.Tests`, and the Fuzz Face does not reach `NEWTON_CAPPED` (DEV-010).
- **Blocks.** Selected components are captured as a reusable block, a LiveSPICE subcircuit schematic in the block library (T-052); the selection can be replaced by one instance of it without changing the circuit (T-040). Input, Speaker and Port components cannot be captured (T-041), block names follow the plug-in name rule and an existing block is not overwritten (T-045), and deeply nested blocks are refused rather than built (T-042). Every control inside a block is listed under its instance path, such as `X1/Treble`, so two instances move independently (T-004, T-005). In the editor, **Capture block** is enabled for a capturable selection (T-062) and **My Blocks** in the library lists the blocks.
- **Per-design VST3 export.** A design becomes a C++ project that builds into a VST3 plug-in through iPlug2. The plug-in has one parameter per control (T-020, T-028), a stable ID derived from the name and layout (T-033), and an engine that reproduces the editor's own output (T-022) and the ngspice references (T-023), also at 44.1, 88.2 and 96 kHz (T-029) and with the control layer's tapers, switches, groups and ramps (T-032). The generated code compiles with warnings as errors (T-021) and the built plug-in passes pluginval at strictness 5 (T-024). Names outside the plug-in name rule and non-empty output folders are refused (T-026, T-027). The editor's **Export VST3…** dialog is described below (T-062).
- **Real-time budget.** The Fuzz Face with both pots swept runs within a quarter of a core at 48 kHz in the editor's engine (T-030) and in the exported engine (T-031); `docs/perf/BASELINE.md` has the figures of the last green CI run.

## Building and running

You need the .NET 10 SDK and Node.js 22.

```
cd SpiceForgeWebUI && npm ci && npm run build && cd ..
dotnet build SpiceForge.slnx -c Release
dotnet run --project PedalDesigner.Cli -c Release -- serve
```

`pd serve` prints one line, `URL: <address>`, and serves the editor there. CI builds and tests on `ubuntu-24.04` and `windows-2022` only (T-082), and none of its checks can be skipped past (T-080, T-081). The `pd` command also runs everything the editor does without it: `pd render`, `pd preflight`, `pd block capture`, `pd export emit`, `pd export build`, `pd bench` and `pd controls`.

### Entering values, running pre-flight, capturing blocks

Select a component and type a value such as `4k7` in its properties and press Enter (T-060). **Pre-flight** in the toolbar checks the schematic shown and lists each problem under the workspace; click a problem to select the components involved (T-061). Select components and press **Capture block…**, name the block (and, if you want, its ports) and it appears under **My Blocks** in the library; clicking it there opens it in a tab. Placing a block into another schematic is not offered in the editor in version 1: use `pd block capture --replace-out` (DEV-013).

### Exporting a VST3

Press **Export VST3…**, give the plug-in a name and an output folder and press **Build**. The dialog compares the settings of the simulation you are hearing with the export's fixed 8x oversampling, linear resampling and iteration cap 8; when they differ, Build waits until you confirm (`tests_extra/test_ui_export.py`). The build runs on this computer, so the toolchain has to be installed; when something is missing the dialog lists it and the build exits with code 5 (T-025).

- **Windows x64:** Visual Studio 2022 or later with the C++ tools (`Microsoft.VisualStudio.Component.VC.Tools.x86.x64`), CMake (Visual Studio's own copy counts) and git.
- **Linux x64:** CMake, Ninja, pkg-config, a C++ compiler (g++ or clang++), git, and the development files for GTK 3, X11, GL, FreeType and Fontconfig (`pkg-config --exists gtk+-3.0 x11 gl freetype2 fontconfig` must succeed).
- The first build fetches iPlug2 and the VST3 SDK at pinned commits into a cache folder, so it needs network access to GitHub; later builds use the cache.

## Limitations of version 1

- There is no macOS support; Windows x64 and Linux x64 only.
- No binary releases are published; the plug-in is built from source on your own machine.
- The exported plug-in supports the host rates 44.1, 48, 88.2 and 96 kHz; at any other rate it passes its input through unchanged.
- My Blocks' promoted controls cannot be renamed or hidden: every control inside a block is exposed under its instance path (D-018).
- A design whose controls move a bias point far from the export-time one can drift audibly for up to its bias time constant after loading, and in hosts that stop processing on transport stop, after each stop (D-017). The listening checks at gate G-LISTEN listen for it.
- A file opened from the browser's own computer (dropped on the page) opens in an untitled tab; Open… keeps the file's path (DEV-011).
- The op-amp-at-rail and BJT-saturation warnings are not implemented.

## Based on

Pedal Designer is a fork of [SpiceForge](https://github.com/mikeoliphant/SpiceForge) by Mike Oliphant (MIT licence), which is built on [LiveSPICE](https://github.com/dsharlet/LiveSPICE) by Dillon Sharlet (MIT licence). The SpiceForge README follows unchanged below this section.

---

# SpiceForge

SpiceForge simulates guitar pedal and amplifier circuits in real time from their schematics. It includes a schematic editor
that runs in a browser or a window of its own, playing through ASIO or JACK, on Windows and Linux.

<img width="1384" height="861" alt="SpiceForge" src="https://github.com/user-attachments/assets/f7ef4b52-d25a-412a-895d-75272ee5da06" />

## Based on LiveSPICE

SpiceForge is built on the low-level core of [LiveSPICE](https://github.com/dsharlet/LiveSPICE). It uses LiveSPICE's schematic files (`.schx`) and component libraries, and LiveSPICE's own
analysis turns each schematic into its circuit equations. SpiceForge's own engine starts from those equations.
LiveSPICE's simulation is also the reference SpiceForge is validated against, and LiveSPICE's test circuits are its
test suite.

## What it adds

- **Live knobs and switches.** Pots and switches are fully dynamic under live simulation.
  This is done without sacrificing accuracy. It has a small performance cost over fixed pots/switches, but the
  new engine still runs about 30% faster than the original LiveSPICE circuit simulation. See the [circuit benchmarks](DesignDocs/CircuitBenchmarks.md) for the full results.
- **A new, cross-platform application.** It runs in a browser, served by a local server. It features a circuit editor and a live simulation with meters, a scope and
  output selection, and audio through ASIO and JACK. Packages are built for Windows and Linux.
- **Cross-platform DAW plugins.** CLAP and VST3, on Windows and Linux (using [AudioPlugSharp](https://github.com/mikeoliphant/AudioPlugSharp)).
- **Better resampling.** Sinc resampling around the oversampled circuit is an option, in place of LiveSPICE's linear
  interpolation and averaging.

`DesignDocs/LessonsLearned.md` records what was tried and measured. `CREDITS.md` lists the projects SpiceForge
builds on.

## Getting it

You can find binaries in the [Releases section](https://github.com/mikeoliphant/SpiceForge/releases/latest).

Binaries are provided for x64 Windows and Linux.

## Current notable limitations

- No macOS package is currently produced - it must be built locally.
- macOS support is untested. It *should* work with JACK audio. macOS Core Audio is not yet implemented.

## Building

You need the [.NET 10 SDK](https://dotnet.microsoft.com/download) and, for the editor,
[Node.js](https://nodejs.org) 22 or later. Clone with the submodules:

```
git clone --recursive https://github.com/mikeoliphant/SpiceForge.git
cd SpiceForge
```

**Everything:**

```
dotnet build SpiceForge.slnx -c Release
```

**The editor:** build the web front end, then run the server, which opens the editor in a window of its own:

```
cd SpiceForgeWebUI && npm ci && npm run build && cd ..
dotnet run -c Release --project SpiceForgeServer -- --open app
```

Build in Release. A Debug build simulates four to five times slower.

**Packages** (a Windows installer and zip, a Linux tarball, each with the plugin) go into `artifacts/`. The plugin is
in them for the platforms whose AudioPlugSharp adapters are built: this machine's are built when missing (with CMake),
and CI builds the Linux ones on Linux. The installer needs
[Inno Setup 6](https://jrsoftware.org/isinfo.php).

```
dotnet run -c Release --project SpiceForge.Package
```

**The plugin:** `SpiceForgePlugin` builds with AudioPlugSharp 0.8, from its submodule. Its DAW plugins (CLAP and VST3)
also need AudioPlugSharp's native adapters, built once with [CMake](https://cmake.org) 3.20 or later and a C++20
compiler:

```
cmake -S SpiceForgePlugin/Dependencies/AudioPlugSharp/AudioPlugSharpBridge/Native -B SpiceForgePlugin/Dependencies/AudioPlugSharp/AudioPlugSharpBridge/bin/native-build
cmake --build SpiceForgePlugin/Dependencies/AudioPlugSharp/AudioPlugSharpBridge/bin/native-build --config Release --target stage_adapters
dotnet build SpiceForgePlugin/SpiceForgePlugin -c Release
```

The build then makes `clap/SpiceForgePlugin` and `vst3/SpiceForgePlugin.vst3` in
`SpiceForgePlugin/SpiceForgePlugin/bin/Release/net10.0`: copy them to your CLAP or VST3 folder. To run the plugin as
an application instead (ASIO, ALSA or JACK):

```
dotnet run -c Release --project SpiceForgePlugin/SpiceForgeHost
```

**Checks:** `SpiceForge.Validate` holds them, for example `server` (the server and editor) and `processor`:

```
dotnet run -c Release --project SpiceForge.Validate -- server
```

## License

MIT. See [LICENSE](LICENSE). Dependencies keep their own licenses, listed in [CREDITS.md](CREDITS.md).
A full set of applicable licenses is provided with the binaries distributed in the [Releases section](https://github.com/mikeoliphant/SpiceForge/releases). If you find any omissions, please let me know.
