---
id: L-20261216T200100Z-measure-a-plan-premise-before-writing-its-test
title: A test written from a plan's expected figure (the Fuzz Face earns NEWTON_CAPPED) was written before the figure was measured, and the figure was wrong
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Low
tags: [tech:testing, phase:implementation, kind:assumption]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-16T20:05:00Z
---
## Trigger
`tests_extra/test_preflight_cost.py::test_fuzz_face_warns_that_the_solver_hit_its_limit` failed on both runners at 07c842a: pre-flight reported no warning for the fixture Fuzz Face.
## What went wrong
PLAN.md S-010 action 4 says the Fuzz Face warns `NEWTON_CAPPED` (more than 0.1 % of steps capped in the measured second). I wrote the test and the implementation without first running `pd bench` on the fixture. Measured afterwards: 365 capped steps in two seconds on both runners (0.095 % of one second's 384,000 steps), 0 for the TS-9; the same 365 for LiveSPICE's Tests/Unstable/Fuzz Face.schx.
## Correction
The threshold stays as D-008 states it. Its two sides are tested on constructed bench results in xUnit; the real-circuit test requires the check to run and records the figures; DEV-010 and AR-002 tell the planner.
## Prevention rule
Before writing a test that expects a measured quantity to be above or below a threshold, run the measurement once (CI notice or local run) and put the figure in the test's docstring. If the plan's expectation is contradicted, record the deviation instead of bending the threshold or the fixture.
## Detection check
`grep -n "capped_steps" tests_extra/test_preflight_cost.py` shows the figures recorded in the test.
## Evidence
CI at 07c842a (ubuntu job 153704316286, windows job 153704316881) and the diagnostic run after it (ubuntu 153727172136: `fuzz_face.schx capped 365`, `ts9.schx capped 0`, `Fuzz Face.schx capped 365`).
