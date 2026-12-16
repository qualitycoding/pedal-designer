---
id: K-20261216T200200Z-fuzz-face-fixture-caps-365-newton-steps-in-two-seconds
statement: "In a 2 s `pd bench` at 48 kHz, block 128, 8x linear oversampling and iteration cap 8, the fixture fuzz_face.schx and LiveSPICE's Tests/Unstable/Fuzz Face.schx each report 365 capped Newton steps (0.095 % of one second's 384,000 steps) and ts9.schx reports 0, on both ubuntu-24.04 and windows-2022."
status: current
supersedes: []
tags: [subject:pedal-designer-engine, tech:newton, phase:verification]
applies_to_version: "pedal-designer impl 07c842a to 4a246ee"
source: { url: "https://github.com/qualitycoding/pedal-designer/commit/4a246ee13f4b191d039acd02735856b11d50c0f9", doi: "", title: "CI at the implementation branch (test_preflight_cost failure message)", locator: "ubuntu job 153727172136 and windows job 153727172850, test_fuzz_face_warns_that_the_solver_hit_its_limit", accessed: "2026-12-16", tier: 3 }
confidence: single-source
derived_from: []
discovered_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-16T20:10:00Z
---
Measured by this run's CI; the same count on both runners suggests it is deterministic. Where in the two seconds the 365 fall was not measured separately; pre-flight's measured-second check (limit 384) gave no warning.
