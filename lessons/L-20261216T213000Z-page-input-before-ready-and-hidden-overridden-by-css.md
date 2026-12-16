---
id: L-20261216T213000Z-page-input-before-ready-and-hidden-overridden-by-css
title: Two page-glue defects found only by the browser tests: a file given to the page before it was ready, and a hidden element that CSS made visible
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Low
tags: [tech:ui, phase:implementation, kind:assumption]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-16T21:30:00Z
---
## Trigger
CI at bd1f915 (S-012 first cut): T-060 timed out on windows-2022 (symbol-R1 never appeared), T-061 on both runners found the pre-flight panel reading only "Checking…", and `test_export_dialog_without_a_simulation_shows_matching_settings_and_enables_build` found `export-confirm` visible.
## What went wrong
1. The frozen tests give the hidden file input a file as soon as the page has loaded, before the WebSocket connection and the start-up (library, reopened tabs) have finished; my handler sent `file.parse` at once and failed with "Not connected".
2. I showed the pre-flight panel when the run began, so a test that waits for the panel to be visible read it before the result.
3. `.check { display: block }` beats the `hidden` attribute's `display: none`, so the confirm row was never hidden.
## Correction
`openContent` waits for a `ready` promise that start() resolves after the tabs are reopened; the panel appears with the result, and the status bar says the checks are running; `.check[hidden] { display: none }`; `file.parse` also drops a leading byte-order mark.
## Prevention rule
Any page control that a test (or a user) can reach before start-up ends waits for start-up. Any element toggled with `hidden` gets a `[hidden]` rule wherever its class sets `display`. A panel that a test waits on appears when it has its content.
## Detection check
`grep -n "\[hidden\]" SpiceForgeWebUI/static/style.css` lists a rule for each class that sets `display` on a toggled element.
## Evidence
CI at bd1f915: ubuntu job 153786809935, windows job 153786809233.
