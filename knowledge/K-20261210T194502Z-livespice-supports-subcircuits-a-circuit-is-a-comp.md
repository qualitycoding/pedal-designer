---
id: K-20261210T194502Z-livespice-supports-subcircuits-a-circuit-is-a-comp
statement: "LiveSPICE supports subcircuits (a Circuit is a Component, Port components are its terminals, contents are embedded per instance); SpiceForge makes controls inside subcircuits live and names them Instance.Name for the processor, but its name and group matching also accept unqualified names, so repeated blocks with the same inner pot names collide at load and with same-named top-level pots, and groups gang across instances; LiveSPICE has no control-promotion concept."
status: current
supersedes: [K-20261210T183006Z-livespice-supports-subcircuits-a-circuit-is-a-comp]
tags: [subject:livespice, domain:audio, tech:csharp, phase:research]
applies_to_version: "b4403c107a989813409424651eddfd400472f953"
source: { url: "https://github.com/mikeoliphant/LiveSPICE/blob/b4403c107a989813409424651eddfd400472f953/Circuit/Components/Port.cs", doi: "", title: "Port.cs", locator: "lines 5-33", accessed: "2026-12-10", tier: 1 }
confidence: corroborated
derived_from: [C-007]
discovered_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T19:45:02Z
---
Generated from C-007 in research/claims.json (round 2). Supersedes the round-1 item, whose statement was incomplete or wrong.
