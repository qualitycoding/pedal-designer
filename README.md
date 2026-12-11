# Pedal Designer

Pedal Designer is a guitar-pedal circuit designer with live audio simulation, reusable circuit blocks and VST3 plug-in export.

## What this fork adds

- **Value entry in RKM and SI forms.** `4k7`, `2M2`, `4R7`, `100n` and `4.7k` are all accepted.
- **Pre-flight checks.** A design is checked before simulation for faults such as a missing ground, a node with no DC path and a shorted supply.
- **Blocks.** A selection of components can be captured as a reusable block and placed again from a library.
- **Per-design VST3 export.** A design is turned into generated C++ and built into a VST3 plug-in through iPlug2.

## Based on

Pedal Designer is a fork of [SpiceForge](https://github.com/mikeoliphant/SpiceForge) by Mike Oliphant (MIT licence), which is built on [LiveSPICE](https://github.com/dsharlet/LiveSPICE) by Dillon Sharlet (MIT licence). The SpiceForge README follows unchanged below this section.

## Limitations of version 1

- There is no macOS support.
- The op-amp-at-rail and BJT-saturation warnings are not implemented.
- No binary releases are published; the plug-in is built from source on the user's own machine.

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
