---
id: L-20261217T001500Z-test-scripts-with-the-relative-paths-the-ci-run-uses
title: The listening scripts were tested with absolute paths, and the first 75-minute CI build failed on a relative one
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Medium
tags: [tech:ci, phase:implementation, kind:test-gap]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-17T00:15:00Z
---
## Trigger
The evidence build (run 49926022622) made all twelve ngspice references (72 minutes) and then failed: `compile_harness` ran g++ with `cwd=<export folder>` and relative source paths ("build/listen/work/export_clipper/..." not found).
## What went wrong
I tested make_listen_cands.py and render_demos.py locally with absolute `--work` paths under /tmp; build_all.sh passes relative ones. The references, which cost most of the time, were not kept, because nothing uploaded them.
## Correction
listenlib resolves every folder and file path before use; the workflow uploads `build/listen/ref`, `cand` and METRICS.md with `if: always()`.
## Prevention rule
Run a script that a long job will call with exactly the arguments the job passes (relative paths, same cwd) before starting the job, and make a long job upload its expensive intermediate results even when a later stage fails.
## Detection check
`python3 tools/listen/make_listen_cands.py --work build/lt/work ...` from the repository root with the stub pd completes its renders.
## Evidence
EXECUTION_LOG.md S-LISTEN rows; run 49926022622.
