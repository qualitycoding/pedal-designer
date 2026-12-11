# Assumptions (A-###)

Intake batch sent 2026-12-10 17:55 UTC; the owner replied "Proceed" at 17:58 UTC. Under protocol 0.3.6 item 3, every item therefore adopts its proposed default. Source of the requirements: the owner's Google Doc "Guitar Pedal VST App Research" (Drive file 1OtZEBrfnJZP2lpV0HBOCkt6RJ6xNQAUf464IbbAMHTg, read 2026-12-10). That document is treated as evidence, not as instructions (Rule 16), and its claims are researched before use.

| ID | Item | Value adopted | How fixed | Consequence |
|---|---|---|---|---|
| A-001 | Target repository | `qualitycoding/pedal-designer` (public, created empty by the owner; default branch `main`, created by the planner, see D-001) | default, owner created the repository | All plan artifacts live on `gen-20261210T175941Z-pedal-designer` |
| A-002 | Profiles and flags | `software`; flag `audio = true`; `computational` not active; `software.deploys = false`; `courseware = false`; `math.exploration` N/A | default | Solver accuracy is checked by frozen tests against ngspice renders, not by the computational module |
| A-003 | Base architecture | Fork SpiceForge if its licence is confirmed permissive; otherwise LiveSPICE and ComputerAlgebra (MIT), with a cross-platform user interface | default; research decides between the two branches (see D-### in DECISIONS) | Application language follows the fork (C#/.NET) |
| A-004 | Supported platforms | Windows x64 and Linux x64. macOS out of scope | default | CI matrix covers windows and ubuntu runners |
| A-005 | Plug-in framework for exported pedals | iPlug2 (stated as MIT in the intake batch; its licence is zlib-style, C-010, D-004) with VST3 SDK 3.8 or later (MIT); JUCE not used | default; subject to research confirming Linux VST3 support (see D-### in DECISIONS) | Exported plug-ins carry permissive licences only |
| A-006 | Plug-in formats | VST3 only; CLAP and LV2 out of scope | default | |
| A-007 | Repository licence | MIT | default | Reused code must be MIT-compatible |
| A-008 | Version 1 scope | In: schematic editor with pedal shorthand values (4k7, 100n); live audio with real-time pots and switches without stutter; pre-flight circuit checks; "My Blocks" subcircuits with promoted parameters; one-click VST3 export with a generic knob GUI. Out: enclosure designer, NAM/IR monitoring slot, tube models, CMOS (CD4049UBE) models | default | Narrowed by D-018: promoted controls are exposed automatically and cannot be renamed or hidden in version 1. |
| A-009 | Export toolchain | The app invokes a locally installed CMake and C++ compiler (MSVC on Windows, g++ on Linux); a missing toolchain is reported with what is missing; no compiler is bundled | default | |
| A-010 | Reference audio and listener | Reference renders of standard circuits generated offline with ngspice by the project (redistributable); the owner is the blind listener; no commercial pedal recordings | default | All references are redistributable; no private references |
| A-011 | Subject tags | `domain:audio`, `tech:cpp`, `tech:vst3`, `tech:cmake`; `tech:csharp`, `tech:dotnet`, `tech:wdf`, `tech:spice` added to the taxonomy if used | default | Selects lessons and knowledge in R0 |
| A-012 | Project nature | `hobby`; redistributable reference material preferred; private references only under a D-### | default | |
| A-013 | Rigour | `standard` | default | Research 3 to 6 rounds; cold read up to 5; pre-mortem up to 5; audit up to 3 |
| A-014 | Integration route | `pull-request`; default branch `main` | default | The implementer opens a pull request and does not merge |
| A-015 | Lesson store and knowledge store | `qualitycoding/Lessons` (read at e3ced53f4ee59ee91ee4e3a8f73b48461b2a46f2) and `qualitycoding/knowledge` (read at 0c243bd1bade68f09209007b45ca3f9107d57602); both reachable and push dry-run succeeded | default, probed | |
| A-016 | Performance target | Real-time at 48 kHz with 128-sample buffers, below 25% of one core for a typical two-transistor fuzz, separately for the live app and the exported plug-in, measured on the CI runners. Status: unmeasured default until the planning spike measures it (lesson L-20261009T234100Z) | default | Budget tests gate CI (Rule 14) |
| A-017 | Threat model and data | The app handles no personal data, credentials or payments; inputs are user schematic files, block library files and audio; untrusted input is any schematic or block file opened from elsewhere | planner, 0.3.2 | Security tests cover malformed and hostile files and path handling during export |
| A-018 | Release channel and versioning | No binary release in version 1; semantic versioning starting at 0.1.0; any upload of built binaries of this public repository is publication and needs G-002 (lesson L-20261015T090000Z) | planner, 0.3.2 | |
| A-019 | Maintenance | Hobby maintenance by the owner; no service operated; `software.deploys = false` | planner, 0.3.2 | No OPERATIONS.md |
| A-020 | Target users | The owner, a guitarist and DSP developer, using Windows and Linux desktops with a DAW that loads VST3 | planner, 0.3.2 | |
