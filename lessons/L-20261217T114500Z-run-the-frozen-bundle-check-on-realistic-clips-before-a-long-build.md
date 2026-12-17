---
id: L-20261217T114500Z-run-the-frozen-bundle-check-on-realistic-clips-before-a-long-build
title: A frozen bundle test failed after a long evidence build because my local rehearsal used stems that differ by -100 dB at every point
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Medium
tags: [tech:listening-evidence, phase:verification, kind:premise]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-17T11:45:00Z
---
## Trigger
Evidence build 4 (run 50007819256): accuracy check passed, then T-070 failed on pair-06: clip fits reference stem at -126.0 dB, candidate stem at -120.2 dB, margin 5.8 dB (needs 6.0).
## What went wrong
My rehearsal of T-070 used references plus white noise at -100 dB, so every clip differed from its candidate by about -100 dB. The real clipper stems differ by -100 dB over the whole stem but by -121 dB inside the first second, where the 24-bit rounding floor of a -23 dBFS clip (-126 dB) leaves almost no room for the test's 6 dB margin. The test stopped at its first failing pair, so one failure hid what the other eleven would do.
## Correction
DEV-017: 3 s clips, and a report of all twelve pairs (tools/listen/pair_fit_report.py) before T-070 runs. A first attempt, a louder clip level, gained about 1 dB only, because the palm-riff clip has a 21.6 dB crest; I had not checked the crest factors before spending a build on it.
## Prevention rule
Before a build that tests a fix, compute from the data I already have whether the fix can reach the threshold. Rehearse a frozen check with inputs that differ from each other by the smallest amount the real data can, not a typical one, and where a check stops at its first failure, report every case before it runs so that one long run answers all of them.
## Detection check
METRICS.md lists all twelve pairs with their margins at each clip level.
## Evidence
EXECUTION_LOG.md S-LISTEN rows; run 50007819256; DEV-017.
