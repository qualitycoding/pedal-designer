---
id: K-20261210T183007Z-livespice-s-quantity-parse-takes-an-si-prefix-only
statement: "LiveSPICE's Quantity.Parse takes an SI prefix only as the last character after a digit or space, so RKM notation such as '4k7' is not read as 4700."
status: current
supersedes: []
tags: [subject:livespice, domain:audio, tech:csharp, phase:research]
applies_to_version: "b4403c107a989813409424651eddfd400472f953"
source: { url: "https://github.com/mikeoliphant/LiveSPICE/blob/b4403c107a989813409424651eddfd400472f953/Circuit/Utils/Quantity.cs", doi: "", title: "Quantity.cs", locator: "lines 49-78", accessed: "2026-12-10", tier: 1 }
confidence: single-source
derived_from: [C-008]
discovered_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T18:30:07Z
---
Generated from C-008 in research/claims.json; all sources for the claim are listed there.
