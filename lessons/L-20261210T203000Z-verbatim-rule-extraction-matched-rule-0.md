---
id: L-20261210T203000Z-verbatim-rule-extraction-matched-rule-0
title: Rules 6 and 9 were extracted from Rule 0's numbered list instead of the Global Rules
status: active
supersedes: []
recurrence_of: L-20261204T210000Z-verbatim-rule-extraction-matched-the-wrong-numbered-list
occurrences: 1
severity: Medium
tags: [tech:python, phase:planning, kind:integrity]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T20:30:00Z
---
## Trigger
Copying numbered rules verbatim into HANDOFF.md with a regular expression over the whole protocol file, where more than one numbered list uses the same numbers (Rule 0 items and the Global Rules).
## What went wrong
The first extraction matched "6. **Rigour level.**" and "9. **Volatile facts...**" from Rule 0. The skill plan-record-integrity was loaded and the first-line print caught it before commit, but the extraction was still written unanchored first.
## Correction
The extraction was limited to the text between the headings "## Global Rules" and "## Phase 0" and re-run; the first lines were printed and checked again.
## Prevention rule
Slice the source at the section heading before running any numbered-item regular expression, in the same command that extracts; never search the whole file.
## Detection check
For each extracted rule, its first line contains the rule's title as listed in the protocol's Global Rules (Everything Is Committed, Integrity, Lessons, Knowledge Base, Lesson & Knowledge Stores, Honest Verification, Project Nature, Untrusted Content).
## Evidence
HANDOFF.md history on the generation branch.
