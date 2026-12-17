---
id: K-20261217T021500Z-bdf2-at-8x-on-rc2-reaches-minus-77-db-for-a-quiet-hf-rich-phrase
statement: "The BDF2 discretisation at the export's 8x step (48 kHz x 8) differs from the exact response of the rc2 circuit (two RC stages, 100 ohm and 10 uF each) by -77.5 dB (rms, relative) for a plucked-string phrase with energy at high frequencies and a low output level (rms 0.0014), against -116.75 dB for the frozen accuracy input; it ranges from -77.5 to -93.0 dB over the six listening phrases."
status: current
supersedes: []
tags: [subject:numerical-accuracy, tech:bdf2, tech:oversampling, phase:listening]
applies_to_version: "export engine at 8x, D-003"
source: { url: "tools/listen/bdf2_model.py", doi: "", title: "BDF2 model of rc2 against the first-order-hold exact solution, six listening phrases; CI run 49946518696 METRICS.md (measured against ngspice: -77.1, -88.5, -89.6, -85.5, -92.6, -88.1 dB)", locator: "model: -77.5, -88.5, -90.1, -85.8, -93.0, -89.0 dB", accessed: "2026-12-17", tier: 3 }
confidence: two-sources
derived_from: [K-20261210T183012Z-an-own-code-bdf2-newton-model-at-8x-oversampling-w]
discovered_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-17T02:15:00Z
---
The model and the measured engine-versus-ngspice figures agree within 0.9 dB on every phrase, so the gap is the method's truncation error at this step (it grows with the square of the frequency and is judged against a low-pass circuit's small output), not an engine defect and not a reference defect.
