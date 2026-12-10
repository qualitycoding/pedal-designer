---
id: L-20261210T215000Z-review-step-missing-test-owner-dependency
title: S-REVIEW required tests green whose owning step (S-011) was not among its dependencies
status: active
supersedes: []
recurrence_of: L-20261130T172523Z-done-when-tests-need-later-steps-stubs
occurrences: 1
severity: Medium
tags: [tech:python, phase:planning, kind:verification-gap]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T21:50:00Z
---
## Trigger
A late step whose Done-when says "every frozen test passes except ...", in a plan whose dependency graph is not a single chain.
## What went wrong
S-REVIEW depended only on S-013, so S-011 (owner of T-030/T-031) was not an ancestor; cold-read pass 3 found it, together with a test-id count that mixed distinct ids (43) and testcases (85).
## Correction
S-REVIEW depends on S-011 and S-013; S-002's Done-when states both counts.
## Prevention rule
For any Done-when that names "all tests except X", compute the set of owning steps from TRACEABILITY.md and check each is an ancestor of the step.
## Detection check
A script over PLAN.md and TRACEABILITY.md prints no step whose Done-when tests have an owner outside its ancestor set.
## Evidence
research/coldread/pass-3.md
