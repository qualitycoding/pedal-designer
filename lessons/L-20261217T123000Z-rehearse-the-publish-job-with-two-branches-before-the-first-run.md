---
id: L-20261217T123000Z-rehearse-the-publish-job-with-two-branches-before-the-first-run
title: The publish job named both orphan branches with the shell's process id, so the second branch failed after the first was pushed
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Medium
tags: [tech:github-actions, phase:verification, kind:premise]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-17T12:30:00Z
---
## Trigger
Evidence build 6 (run 50031476359): the build job passed T-070; the publish job pushed evidence/G-LISTEN, then failed with "a branch named 'evidence-new-2092' already exists" on evidence/G-LISTEN-key.
## What went wrong
The temporary orphan branch was named `evidence-new-$$`; `$$` is the same in the whole script, and both worktrees share one repository, so the second call collided. I had checked the script with `bash -n` and a YAML parse but never ran the function twice, and the publish job can only be tested by a full build.
## Correction
The name includes the target branch. A rerun with unchanged trees now reports "unchanged" instead of failing on an empty commit.
## Prevention rule
A function that is called more than once in a workflow is run at least twice, against a local bare repository, before the workflow is committed; a syntax check is not a rehearsal.
## Detection check
`python -c` extraction of the Publish step and a three-run rehearsal against `git init --bare` (new, unchanged, changed) all succeed.
## Evidence
Run 50031476359 job 154251739969; EXECUTION_LOG.md S-LISTEN rows.
