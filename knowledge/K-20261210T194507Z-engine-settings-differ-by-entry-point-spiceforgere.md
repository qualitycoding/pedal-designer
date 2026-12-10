---
id: K-20261210T194507Z-engine-settings-differ-by-entry-point-spiceforgere
statement: "Engine settings differ by entry point: SpiceForgeRenderer uses linear resampling, 8x and a fixed Newton cap of 8; SchematicProcessor linear, 8x, cap 8; the SpiceForge plug-in sinc, 4x, cap 32 with 40 samples of latency it cannot report."
status: current
supersedes: []
tags: [subject:spiceforge, domain:audio, tech:csharp, phase:research]
applies_to_version: "73b0f3f"
source: { url: "https://github.com/mikeoliphant/SpiceForge/blob/73b0f3f04f512b176db4f7f6ab7d9587c00e26bd/SpiceForgeRenderer/Program.cs", doi: "", title: "SpiceForgeRenderer Program.cs", locator: "lines 18-21", accessed: "2026-12-10", tier: 1 }
confidence: corroborated
derived_from: [C-031]
discovered_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T19:45:07Z
---
Generated from C-031 in research/claims.json (round 2).
