---
id: K-20261210T194503Z-livespice-models-a-diode-as-is-exp-v-n-vt-1-with-a
statement: "LiveSPICE models a diode as IS*(exp(V/(n*VT))-1) with a linear extension above x=50 and a thermal voltage VT of 25.35 mV, so an ngspice reference needs TEMP=TNOM of 21.0246 degC (kT/q = 25.35 mV) and N, IS copied."
status: current
supersedes: [K-20261210T183014Z-livespice-models-a-diode-as-is-exp-v-n-vt-1-with-a]
tags: [subject:livespice, domain:audio, tech:csharp, phase:research]
applies_to_version: "b4403c107a989813409424651eddfd400472f953"
source: { url: "https://github.com/mikeoliphant/LiveSPICE/blob/b4403c107a989813409424651eddfd400472f953/Circuit/Components/Diode.cs", doi: "", title: "Diode.cs", locator: "lines 35-51", accessed: "2026-12-10", tier: 1 }
confidence: verified
derived_from: [C-015]
discovered_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-10T19:45:03Z
---
Generated from C-015 in research/claims.json (round 2). Supersedes the round-1 item, whose statement was incomplete or wrong.
