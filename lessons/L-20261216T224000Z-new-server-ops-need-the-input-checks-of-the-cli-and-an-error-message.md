---
id: L-20261216T224000Z-new-server-ops-need-the-input-checks-of-the-cli-and-an-error-message
title: A new server op that took text (file.parse) skipped the XML checks the pd commands apply, and a failing build surfaced as an internal error with a stack trace
status: active
supersedes: []
recurrence_of: null
occurrences: 1
severity: Medium
tags: [tech:security, phase:review, kind:omission]
recorded_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-16T22:40:00Z
---
## Trigger
S-REVIEW of the S-012 diff: `FileService.Parse` called `XDocument.Parse` directly, and `ExportService.Build` mapped only ToolchainMissingException and InputException, so the InvalidOperationException of a failed cmake step reached the client as `ErrorCodes.Internal` with `ex.ToString()`.
## What went wrong
I wrote the op by copying `Read` (upstream, a path the user chose) and not the guarded readers that `pd` uses for files (SchematicGuard, T-043); text sent by a page is less trusted than that. For the build, I tested the success and the toolchain-missing paths but not what the dialog shows when cmake fails.
## Correction
`Parse` and `Read` call `SchematicGuard` first and read with DTDs prohibited; `Build` maps InvalidOperationException to an io_error with the message alone.
## Prevention rule
Every server op that takes schematic text or a path goes through `SchematicGuard` before any XML reader; every op that runs a child process maps its failure types to an ApiException with a message meant for the person.
## Detection check
`grep -n "XDocument.Parse\\|XElement.Parse" SpiceForgeServer/Documents/*.cs` shows none without a guard call above it.
## Evidence
reviews/CODE_REVIEW.md R-001 and R-002.
