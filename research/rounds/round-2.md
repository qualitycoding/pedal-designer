# Research round 2 (2026-12-10)

Steps: R3 synthesis of round 1; R4 depth (SpiceForge control matching, subcircuit storage, pluginval output strings, entry-point defaults); R5 adversarial pass by a fresh-context T2 agent (report: research/rounds/r5-adversarial-report.md, scripts in research/spikes/sp05-r5/); R6 spikes SP03 (PyPI pins), SP04 (T-070 can pass and fail on a bundle built by the skill's make_blind_pairs.py; oracle runs of T-001 to T-003 and T-010/T-011 green), SP06 (ngspice thermal voltage).

## Findings that changed the plan
- C-005 weakened: the exported engine needs more than the step lambda; D-003 rewritten (lesson L-20261210T194600Z).
- C-007 weakened, C-028 added: nested control names collide; D-006 control naming rewritten (lesson L-20261210T194700Z).
- C-015 corrected to TEMP = TNOM = 21.0246 degC and verified by SP06 (C-034); references regenerated (lesson L-20261210T194800Z).
- C-031: entry points use different engine settings; D-003 fixes linear, 8x, cap 8 for render, bench, preview and export.
- C-032: iPlug2 skips VST3 silently without the SDK; D-004 and T-024 assert the bundle and binary exist.
- C-035: pre-flight must check values; D-007 gains INVALID_VALUE, fixture pf_bad_value.schx and T-044.
- Accuracy references cover one memoryless nonlinear and one linear circuit only (R5 finding 6); D-011 states the scope; nonlinear circuits with memory rely on T-022 parity and S-LISTEN.
- pluginval on headless Linux needs xvfb: D-004 wraps it in `tools/ci/pluginval.sh` with `xvfb-run -a`.
- The test design depended on guessed pluginval output; replaced by strings read from pluginval v1.0.4's source (C-030).

## Confidence changes
C-005 single-source -> corroborated (restated); C-015 single-source -> verified (restated); C-007 restated (corroborated).

## Sources checked
| # | Source | URL | Accessed | Outcome | Reason | Licence (read where) |
|---|---|---|---|---|---|---|
| 1 | SpiceForge CircuitLoader.cs, DynamicPots.cs, SpiceForgePlugin.cs, LinearPortReduction.cs, CircuitInterpreter.cs @73b0f3f | https://github.com/mikeoliphant/SpiceForge | 2026-12-10 | used | C-005, C-006, C-028, C-031 | MIT (LICENSE) |
| 2 | LiveSPICE Tests/Circuits/Subcircuit Tone Stacks.schx, Components (Input, Speaker, Diode, BaseComponents, Resistor, Capacitor, Rail) @b4403c1 | https://github.com/mikeoliphant/LiveSPICE | 2026-12-10 | used | C-016, C-029, fixture geometry | MIT (LICENSE) |
| 3 | pluginval v1.0.4 Source/PluginTests.cpp, Source/Validator.cpp | https://github.com/Tracktion/pluginval | 2026-12-10 | used | C-030 | GPL-3.0 per upstream (not read; tool only) |
| 4 | audio-blind-listening-validation skill and scripts @43f4395 | https://github.com/qualitycoding/skills | 2026-12-10 | used | S-LISTEN design, T-070 | Apache-2.0 (LICENSE) |
| 5 | PyPI JSON for numpy, pytest, playwright, soundfile | https://pypi.org/pypi/ | 2026-12-10 | used | pins (SP03, SP04) | numpy BSD-3-Clause, pytest MIT, playwright Apache-2.0, soundfile BSD-3-Clause (PyPI metadata, not read from LICENSE files) |
| 6 | R5 reviewer's sources (its table) | research/rounds/r5-adversarial-report.md | 2026-12-10 | used | every row of the R5 table is merged into the register by R7 | see the R5 table |
