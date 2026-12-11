---
id: K-20261211T120202Z-spiceforge-ci-builds-whole-solution-only-on-windows
statement: "SpiceForge's upstream CI builds the whole solution only on Windows; on Linux it builds SpiceForgeServer and SpiceForge.Validate (and the plugin on Ubuntu 22.04)."
status: current
supersedes: []
tags: [subject:spiceforge, tech:dotnet, phase:verification]
applies_to_version: "73b0f3f"
source: { url: "https://github.com/mikeoliphant/SpiceForge/blob/73b0f3f04f512b176db4f7f6ab7d9587c00e26bd/.github/workflows/build.yml", doi: "", title: "build.yml", locator: "jobs per runner", accessed: "2026-12-11", tier: 1 }
confidence: corroborated
derived_from: [AA-17]
discovered_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T12:02:00Z
---
Recorded from the 4.7 assumption audit (research/audit/pass-1.md AA-17), checked by the auditor against the upstream file at the pinned commit.
