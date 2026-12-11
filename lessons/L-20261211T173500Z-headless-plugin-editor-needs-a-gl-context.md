---
id: L-20261211T173500Z-headless-plugin-editor-needs-a-gl-context
title: A VST3 editor built on OpenGL crashes pluginval's Editor test on a runner with no OpenGL context, so the runner's GL must be measured before the plug-in is blamed
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Medium
tags: [tech:iplug2, tech:pluginval, phase:implementation, kind:ci]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T17:35:00Z
---
## Trigger
S-004 validates the iPlug2 template with pluginval at strictness 5 on ubuntu-24.04 and windows-2022.
## What went wrong
On Windows pluginval exited 139 in its Editor test. I first suspected the missing font resource (`resources/main.rc`) and added it; the crash stayed. Only after logging the runner's OpenGL (`wglCreateContext failed`) was the cause clear: the Windows runner offers no usable OpenGL context, while Linux under xvfb has Mesa llvmpipe 4.5.
## Correction
Added GL-version logging to CI before the template step, and a `--skip-gui-tests` run reported as a diagnostic, never as a pass. The failure is a G-004 trigger (question 2, software OpenGL), so it goes to the owner; strictness is unchanged.
## Prevention rule
Before a CI run that opens an OpenGL editor, log the runner's GL renderer and version in the same job, and read it before changing the plug-in's resources or build.
## Detection check
A notice titled `opengl` in each job: renderer and version on Linux, or `::error title=opengl` on Windows.
## Evidence
Run https://github.com/qualitycoding/pedal-designer/actions/runs/48836052149, head 5440c6d652a1635c93914017ca5993e6202b1030.
