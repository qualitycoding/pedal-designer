# Research round 1 (2026-12-10)

Steps run: R0 (see research/PRIOR_KNOWLEDGE.md), R1 (research/QUESTIONS.md), R2 breadth, R3 synthesis, R6 spikes SP01 and SP02. Claims C-001 to C-027 in research/claims.json.

## Environment probes
- `apt-get update` then `apt-get install -y dotnet-sdk-10.0 ngspice` succeeded (dotnet 10.0.115, ngspice-42).
- `dotnet build -c Release` of the cloned SpiceForge core was refused by the session's permission classifier ("Undermining Oversight"). Not retried (lesson L-20261210T182000Z-third-party-build-refused). C# work is therefore verified in CI, not here (D-009).
- Pushing a branch containing `.github/workflows/probe.yml` (trigger `workflow_dispatch` only, so nothing ran) succeeded; deleting that branch failed twice with "remote end hung up" (lesson L-20261210T182100Z-probe-branch-cannot-be-deleted). The branch `probe/workflow-scope` remains on the remote for the owner to delete.

## R3 synthesis
- SpiceForge (MIT, cross-platform, live pots, generic plug-in) covers A-008's live simulation and editor; it lacks RKM entry (C-008), pedal pre-flight checks beyond circuit.check (C-020), a block-capture workflow (subcircuits exist, C-007, but nothing turns a selection into one) and a per-design native VST3 (C-004, C-006).
- The owner's document is wrong on iPlug2's licence (zlib-style, C-010). Recorded as a contradiction; A-005's wording is corrected by D-004.
- References for engine accuracy can be built independently with ngspice provided the reference applies the engine's oversampling operator (C-013, C-017): an over-simple comparison against raw ngspice output would show about -20 dB of error from the averaging alone.
- New questions for round 2: Q2.3 (what runtime code the C++ engine needs), Q6.1 depth (RKM confirmation), Q8 (UILayout and MonoGame only matter if the generic plug-in is kept), CI readability of results without a token (Q7.2).

## Sources checked
| # | Source | URL | Accessed | Outcome | Reason | Licence (read where) |
|---|---|---|---|---|---|---|
| 1 | Owner's research document "Guitar Pedal VST App Research" | https://docs.google.com/document/d/1OtZEBrfnJZP2lpV0HBOCkt6RJ6xNQAUf464IbbAMHTg | 2026-12-10 | used | requirements source; its claims treated as leads | owner's own document (private) |
| 2 | SpiceForge repository @73b0f3f (README, LICENSE, CREDITS, AGENTS, DesignDocs, source) | https://github.com/mikeoliphant/SpiceForge | 2026-12-10 | used | base candidate, C-001 to C-006, C-017 to C-020 | MIT (LICENSE file) |
| 3 | LiveSPICE fork @b4403c1 (Circuit, Tests) | https://github.com/mikeoliphant/LiveSPICE | 2026-12-10 | used | C-007, C-008, C-015, C-016 | MIT (LICENSE file) |
| 4 | LiveSPICE upstream @b2a4bb0 | https://github.com/dsharlet/LiveSPICE | 2026-12-10 | corroborating | licence, structure | MIT (LICENSE file) |
| 5 | ComputerAlgebra @20634f1 | https://github.com/dsharlet/ComputerAlgebra | 2026-12-10 | corroborating | licence | MIT (LICENSE file) |
| 6 | iPlug2 @533d99d (LICENSE.txt, Documentation/cmake.md, Scripts/cmake/VST3.cmake, workflows) | https://github.com/iPlug2/iPlug2 | 2026-12-10 | used | C-009, C-010, C-023 | Zlib-style (LICENSE.txt) |
| 7 | DPF @4238e1c | https://github.com/DISTRHO/DPF | 2026-12-10 | corroborating | fallback shell, ISC-style licence | ISC-style (LICENSE file) |
| 8 | chowdsp_wdf @3c9265b | https://github.com/Chowdhury-DSP/chowdsp_wdf | 2026-12-10 | not relevant | WDF route not chosen (D-003) | BSD-3-Clause (LICENSE file) |
| 9 | Steinberg vst3sdk v3.8.1_build_84 @3cdf9ca | https://github.com/steinbergmedia/vst3sdk | 2026-12-10 | used | C-011 | MIT (LICENSE.txt) |
| 10 | AudioPlugSharp @4701cd9 | https://github.com/mikeoliphant/AudioPlugSharp | 2026-12-10 | corroborating | C-026 | MIT (LICENSE file) |
| 11 | NAudio HEAD 2026-12-10 | https://github.com/naudio/NAudio | 2026-12-10 | used | C-025 | MIT (LICENSE file) |
| 12 | actions/runner-images @1937559 README | https://github.com/actions/runner-images | 2026-12-10 | used | C-023 | MIT (repository LICENSE, not read; README facts only) |
| 13 | git ls-remote tags of actions/checkout, setup-dotnet, setup-node, upload-artifact, cache, Tracktion/pluginval, iPlug2, vst3sdk, SpiceForge, LiveSPICE, AudioPlugSharp, chowdsp_wdf | https://github.com/actions/checkout (and the other repositories named) | 2026-12-10 | used | C-024 pins | n/a (tag metadata) |
| 14 | Ubuntu 24.04 archive (apt-cache policy, packages dotnet-sdk-10.0, ngspice) | http://archive.ubuntu.com/ubuntu | 2026-12-10 | used | C-021 | Ubuntu archive terms; ngspice BSD-3-Clause per Debian copyright (not read: recorded as unknown in register) |
| 15 | PyPI JSON for dotnet-sdk, dotnet, pythonnet, dotnetcore2 | https://pypi.org/pypi/ | 2026-12-10 | not relevant | no .NET 10 SDK on PyPI | n/a |
| 16 | npm registry dotnet-sdk-10.0 | https://registry.npmjs.org/dotnet-sdk-10.0 | 2026-12-10 | not relevant | not found | n/a |
| 17 | Hosts probed and refused: nuget.org, dotnet.microsoft.com, sourceforge.net, livespice.org, dafx26.mit.edu, steinberg.net, iplug2.github.io, kvraudio.com, reddit.com, cdn.jsdelivr.net | (various) | 2026-12-10 | unreachable | session egress policy | n/a |
| 18 | api.github.com repos/qualitycoding/pedal-designer | https://api.github.com/repos/qualitycoding/pedal-designer | 2026-12-10 | used | visibility public, default branch main | n/a |
