---
id: K-20261211T154600Z-shallow-clone-push-needs-merged-history
statement: GitHub rejects a push whose merge commit has a shallow-fetched parent whose own parents were never sent to the remote; deepening that parent's history first makes the push succeed.
status: current
supersedes: []
tags: [subject:git-shallow-push, tech:git, phase:implementation]
applies_to_version: git 2.43.0 against github.com, observed 2026-12-11
source: { url: "", doi: "", title: "Observed in S-001 of this run", locator: "push output, commit 2e0ae48", accessed: 2026-12-11, tier: n/a }
confidence: verified
derived_from: []
discovered_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T15:46:00Z
---
The error text was `did not receive expected object <sha of the upstream parent>` followed by `index-pack failed`. It occurred with the session's git proxy in the path.
