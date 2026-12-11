# GATE G-004 (round 1 of no limit)
- Status: ANSWERED
- Opened: 2026-12-11T17:35Z, commit 5440c6d652a1635c93914017ca5993e6202b1030 (the evidence commit; this record is committed on top of it), step S-004
- Blocks: S-009, S-010 and everything after them
- Continues meanwhile: S-005, S-006, S-007, S-008
## Evidence
Trigger: S-004 builds the iPlug2 VST3 template on both runners, but on the Windows runner pluginval (strictness 5, unchanged) crashes in its Editor test. The Linux runner validates it.

- Run: https://github.com/qualitycoding/pedal-designer/actions/runs/48836052149 at head 5440c6d652a1635c93914017ca5993e6202b1030.
  - Linux job (success): https://github.com/qualitycoding/pedal-designer/actions/runs/48836052149/job/150162995464. Notice "pluginval template": `Num plugins found: 1 SUCCESS`. Notice "opengl": `OpenGL renderer string: llvmpipe (LLVM 20.1.2, 256 bits); OpenGL version string: 4.5 (Compatibility Profile) Mesa 25.2.8-0ubuntu0.24.04.5`.
  - Windows job (failure): https://github.com/qualitycoding/pedal-designer/actions/runs/48836052149/job/150162994615.
    - Annotation "pluginval (template) exit 139": the log passes "Num plugins found: 1", "Open plugin (cold)" (206 ms), "Open plugin (warm)", "Plugin info" and "Plugin programs", then stops after "Starting tests in: pluginval / Editor..." with exit 139 (a crash).
    - Annotation "opengl": `wglCreateContext failed` (tools/ci/gl_version.ps1, line 37). The runner has no OpenGL context beyond the Windows software one, so the editor's NanoVG/OpenGL window cannot be created.
    - Annotation "pluginval nogui diagnostic" (`--skip-gui-tests`, a diagnostic only, not a pass): `exit=0 Num plugins found: 1 SUCCESS`. Every non-editor test passes.
  - The same crash occurred at heads 3fca95c, aafbc3a, bef4a1a and 60b21d1 (the last with `resources/main.rc` embedding the font), so it does not depend on the font resource.
- Dependency list used: the iPlug2 Linux package list of plan/ENVIRONMENT.md (xauth xfonts-base libgl1-mesa-dri libgdk-pixbuf-2.0-dev libglib2.0-dev libgtk-3-dev libfreetype-dev libfontconfig-dev libasound2-dev libjack-jackd2-dev libpulse-dev libgl-dev libx11-dev libx11-xcb-dev libxcb1-dev libxi-dev libxext-dev libxrender-dev libxrandr-dev libxfixes-dev libxcursor-dev), plus `xvfb`, `ninja-build`, `pkg-config` and, added by me for diagnostics, `mesa-utils`. On Windows: Visual Studio 17 2022 (windows-2022 image), CMake. Pins: iPlug2 533d99def597952eb046becd70c86adc34090ff2, VST3 SDK v3.8.1_build_84, pluginval v1.0.4.
- DPF template build result: none tried.
## Questions
1. Switch the export shell to DPF (ISC-style licence), keeping every other decision?
2. Or, when only pluginval's editor tests fail headless, run them under a software OpenGL (Mesa llvmpipe) on that runner?
3. Or drop the failing platform from version 1?

My reading: only the editor tests fail, and only on Windows; the plug-in loads, scans and passes everything else, and Linux passes in full. That is the case question 2 describes. It is your decision; I have changed nothing in the pluginval strictness and have skipped no test.
## Allowed responses
`use-dpf`, `use-software-gl`, `drop-platform: <linux|windows>`, `stop`.
## Response
- Response: use-software-gl
- Given by: repository owner, 2026-12-11 17:44 UTC, via chat
- Verbatim: "use-software-gl"
- Recorded by: implementer, this commit
