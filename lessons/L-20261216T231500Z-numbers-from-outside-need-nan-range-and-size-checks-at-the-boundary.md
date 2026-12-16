---
id: L-20261216T231500Z-numbers-from-outside-need-nan-range-and-size-checks-at-the-boundary
title: Numbers and structures that cross a boundary (host parameter, saved pot position, typed value, XML depth) were checked for form but not for NaN, range, underflow or size
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: High
tags: [tech:validation, phase:adversarial, kind:omission]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-16T23:15:00Z
---
## Trigger
S-ADVERSARIAL, reading the plug-in DSP glue (S-010), the exporter (S-007) and the value parser (S-003) with "what if this number is NaN, infinite, enormous, tiny or the structure is huge".
## What went wrong
`clamp01` in `pd_plugin_dsp.hpp` was `v < 0 ? 0 : (v > 1 ? 1 : v)`, which returns NaN for NaN; a NaN host value made the engine recover on every block (silence for ever; the local reproduction counted 12 recoveries) and a NaN on a switch reached `static_cast<int>(floor(NaN))`. A pot position saved in a schematic (`Wipe`) is a plain `double`, outside the Quantity checks of pre-flight, and became the plug-in's default as it was. `1e-400` parsed to a zero value. Element nesting was limited only for embedded circuits. In each case I had checked that the input had the right form and had not asked what the numbers or sizes could be.
## Correction
NaN is dropped at `setHostValue` and replaced by the default at `reset`; `clamp01` maps NaN to 0 as a last line; export and pre-flight refuse a pot position that is not a finite number from 0 to 1; the value parser refuses a non-zero number that underflows; `SchematicGuard` refuses element nesting beyond 1000.
## Prevention rule
For every value or structure that enters from outside the process (a host, a file, typed text), list at the boundary: NaN, both infinities, below and above the legal range, underflow to zero, and size or depth, and give each a refusal or a clamp with a test. A clamp written with `<` and `>` does not stop NaN; write it as the negation of the accepted range (`!(v >= 0)`).
## Detection check
`grep -n "? 0 : (v > 1" -r PedalDesigner.Export/Template` finds nothing; `tests_extra/test_adversarial.py` and `test_nan_infinite_and_huge_host_values_do_not_reach_the_engine` pass.
## Evidence
reviews/ADVERSARIAL_REVIEW.md A-001 to A-004.
