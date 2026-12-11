---
id: L-20261211T082600Z-integrity-check-shown-failing-on-unrepresentative-input
title: The listening-bundle check was shown failing only with a candidate far from the reference
status: active
supersedes: []
recurrence_of: L-20261007T150400Z-threshold-not-checked-against-reference-spread
occurrences: 1
severity: Critical
tags: [domain:audio, tech:python, phase:specification, kind:verification-gap]
recorded_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T08:26:00Z
---
## Trigger
Demonstrating that a check can fail (ci-gate rule 7) for a comparison whose real inputs will be nearly identical.
## What went wrong
SP04 inverted the key on a bundle whose candidate was a distorted signal; real candidates would be within -80 dB of the references, where the correlation check passes either way. Pre-mortem PM-02 found the check void.
## Correction
T-070 now also requires the reference-side clip to fit the reference stem 20 dB better than the candidate stem (scale and DC fitted, fade edges excluded); SP04b shows it passing as built and failing with the key inverted on a -80 dB bundle.
## Prevention rule
Show a check failing on inputs as close to each other as the real inputs will be, not on an easy contrast.
## Detection check
The failing demonstration's inputs differ by no more than the run's own acceptance threshold.
## Evidence
research/spikes/sp04-bundle-check/check_t070_close.out
