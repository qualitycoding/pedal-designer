---
id: K-20261211T120201Z-iplug2-vst3-calls-onreset-from-setprocessing
statement: "iPlug2's VST3 processor calls OnReset from setupProcessing and from setProcessing(false); VST3 allows setProcessing on the UI or processing thread and asks for no memory allocation there."
status: current
supersedes: []
tags: [subject:iplug2, tech:vst3, phase:verification]
applies_to_version: "533d99d"
source: { url: "https://github.com/iPlug2/iPlug2/blob/533d99def597952eb046becd70c86adc34090ff2/IPlug/VST3/IPlugVST3_ProcessorBase.cpp", doi: "", title: "IPlugVST3_ProcessorBase.cpp", locator: "lines 232, 237-241; vst3_pluginterfaces v3.8.1_build_84 vst/ivstaudioprocessor.h 337-342", accessed: "2026-12-11", tier: 1 }
confidence: corroborated
derived_from: [AA-22]
discovered_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T12:02:00Z
---
Recorded from the 4.7 assumption audit (research/audit/pass-1.md AA-22), checked by the auditor against the upstream file at the pinned commit.
