---
id: K-20261211T120200Z-iplug2-download-vst3-sdk-script-deletes-git-metadata
statement: "iPlug2's download-vst3-sdk.sh deletes the SDK's .git metadata after cloning, so a checkout made with it cannot be verified against a commit."
status: current
supersedes: []
tags: [subject:iplug2, tech:vst3, phase:verification]
applies_to_version: "533d99d"
source: { url: "https://github.com/iPlug2/iPlug2/blob/533d99def597952eb046becd70c86adc34090ff2/Dependencies/IPlug/download-vst3-sdk.sh", doi: "", title: "download-vst3-sdk.sh", locator: "lines 38-42", accessed: "2026-12-11", tier: 1 }
confidence: corroborated
derived_from: [AA-19]
discovered_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T12:02:00Z
---
Recorded from the 4.7 assumption audit (research/audit/pass-1.md AA-19), checked by the auditor against the upstream file at the pinned commit.
