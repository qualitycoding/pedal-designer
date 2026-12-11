---
id: L-20261211T120000Z-late-amendments-contradict-other-files
title: Pre-mortem amendments edited one file and left contradicting text in others
status: active
supersedes: []
recurrence_of: L-20261210T214000Z-amendment-introduced-windows-regression
occurrences: 4
severity: High
tags: [phase:planning, kind:wrong-assumption]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T12:00:00Z
---
## Trigger
Applying a mitigation by text replacement in one plan file (DECISIONS, PLAN or GATES) when the same fact is stated elsewhere: package lists, bench durations, polling caps, gate responses, demo flags.
## What went wrong
The 4.7 audit classified 10 (pass 1), 8 (pass 2) and 3 (pass 3) items as contradicted. Most were self-contradictions introduced by late amendments: D-016 polling cap below the job timeout, a 1 s bench defined to measure nothing, a gate response with no branch, a register row superseded by itself, a test made unable to fail.
## Correction
Each item was amended (D-018, research/audit/pass-1.md to pass-3.md).
## Prevention rule
Before committing an amendment, grep every plan file for each changed identifier, flag or number and update every occurrence, and for each new gate response add the matching Branches entry and Done-when wording.
## Detection check
`git diff` of an amendment commit touches every file that `grep -n <changed term> plan/ HANDOFF.md premortem/` lists.
## Evidence
Round 6 PM6-01 (reset test made tautological by the AA-54 fix), PM6-02 (reset entry point contradicted the fade rule); audit pass 4 P4-05. research/audit/pass-1.md AA-39, AA-46, AA-51; pass-2 items 3, 5, 14; pass-3 C1, C3.
