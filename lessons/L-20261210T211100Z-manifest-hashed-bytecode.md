---
id: L-20261210T211100Z-manifest-hashed-bytecode
title: The frozen-test manifest hashed __pycache__ bytecode written by the red-verification run
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Medium
tags: [tech:python, phase:specification, kind:integrity]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T21:11:00Z
---
## Trigger
Writing a sha256 manifest over tests/ with find after running pytest in that folder.
## What went wrong
find tests -type f picked up tests/__pycache__/*.pyc, which Python rewrites per interpreter and checkout, so sha256sum -c would fail for the implementer.
## Correction
Bytecode removed, a root .gitignore added, the manifest rebuilt excluding __pycache__, and every command runs with PYTHONDONTWRITEBYTECODE=1.
## Prevention rule
Build hash manifests from git ls-files (tracked files only), never from find over a directory a tool has run in.
## Detection check
grep -c pycache tests/FROZEN_MANIFEST.sha256 prints 0.
## Evidence
Cold-read pass 1 report, recorded in research/coldread/pass-1.md.
