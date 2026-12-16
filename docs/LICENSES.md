# Licences

Pedal Designer is MIT licensed (see `LICENSE`). This page lists the licences of what an exported plug-in contains, which is
also what the `NOTICE.txt` written into each export says (plan/DECISIONS.md D-010), and of the tools used to build and test it.

## What an exported plug-in contains

| Component | Licence | Where it comes from |
| --- | --- | --- |
| Generated code, `pd_runtime.hpp` and `pd_plugin_dsp.hpp` | MIT | This repository (`PedalDesigner.Export`) |
| The engine algorithms of SpiceForge, which build on LiveSPICE | MIT | [SpiceForge](https://github.com/mikeoliphant/SpiceForge) by Mike Oliphant at commit `73b0f3f`; [LiveSPICE](https://github.com/dsharlet/LiveSPICE) by Dillon Sharlet |
| iPlug2 | zlib-style licence | [iPlug2](https://github.com/iPlug2/iPlug2) at commit `533d99d`, fetched when the plug-in is built and not copied into this repository |
| VST3 SDK | MIT (from version 3.8) | [Steinberg](https://github.com/steinbergmedia/vst3sdk), tag `v3.8.1_build_84`, fetched when the plug-in is built |
| Roboto font | Apache-2.0 | Christian Robertson; used from iPlug2's examples folder for the editor's labels |

VST is a trademark of Steinberg Media Technologies GmbH.

## What the editor and the repository contain

SpiceForge's own list, with each dependency's licence, is in `CREDITS.md`: LiveSPICE and ComputerAlgebra (MIT), AudioPlugSharp (MIT), UILayout (MPL-2.0, unmodified, file level), NAudio (MIT) and MonoGame (MS-PL, for the existing generic plug-in only). No ASIO SDK code is used.

## Tools that are used but not shipped

| Tool | Licence | Use |
| --- | --- | --- |
| [pluginval](https://github.com/Tracktion/pluginval) v1.0.4 | GPLv3 | Run in CI and by the export tests to validate a built plug-in; a separate program that is not linked into anything here |
| [ngspice](https://ngspice.sourceforge.io/) 42 | BSD-3-Clause | Produces the reference renderings that the accuracy tests compare against |
| [Mesa](https://www.mesa3d.org/) 26.2.4 from [mesa-dist-win](https://github.com/pal1000/mesa-dist-win) | MIT | A software OpenGL driver for the Windows CI runner, so pluginval's editor test has a GL context |
