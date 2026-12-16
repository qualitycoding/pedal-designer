---
id: L-20261216T200000Z-windows-git-status-of-a-fresh-sdk-clone-is-not-clean
title: A "clean checkout" check built on `git status` was written and tested on Linux only; on windows-2022 it rejected a fresh, correct clone of the VST3 SDK
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Medium
tags: [tech:git, tech:windows, phase:implementation, kind:verification]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-16T20:00:00Z
---
## Trigger
The first CI run that fetched iPlug2 and the VST3 SDK through `pd export build` on Windows (tests_extra, 02da230) failed with "The fetched iPlug2 failed verification: the VST3 SDK has local changes". Ubuntu passed. After setting `core.autocrlf=false` it passed once, then failed again at a8ea971 with `local changes: M public.sdk`.
## What went wrong
`IPlug2Cache.Verify` required an empty `git status --porcelain` in the SDK clone. On Windows, line-ending settings and submodule state make that non-empty for a correct clone, and not always the same way. The frozen T-024 used a pre-fetched checkout (`--iplug2`), so no earlier test ran the fetch logic on Windows.
## Correction
All git calls run with `core.autocrlf=false`; the SDK's own files are checked with `--ignore-submodules=all`, and its four submodules by `git submodule status` (each must be at its recorded commit), not by their working trees. The message now includes what git reported.
## Prevention rule
A check of "is this checkout what we pinned" compares commits, not working trees. Code that runs git on both runners is first run on both runners, with its failure message showing git's own output.
## Detection check
`tests_extra/test_export_runtime.py::test_killing_pd_during_the_fetch_leaves_the_next_run_able_to_succeed`, `test_second_export_build_fetches_nothing` and `test_partial_cache_is_repaired`, required on both runners.
## Evidence
CI at 02da230 (windows job 153692088450), a8ea971 (windows job 153739274701 `M public.sdk`), and 4a246ee (both runners passed).
