# GATE G-005 (round 1 of 2)
- Status: ANSWERED
- Opened: 2026-12-17, step S-LISTEN (the evidence commit of this round is e8672492231a4120cd83527a9d7d7ecd3fb814f8; this record is committed on top of the commit that adds tools/listen/bdf2_model.py)
- Blocks: S-LISTEN and S-INTEGRATE (and so S-RETRO and S-KNOW)
- Continues meanwhile: nothing that is left; every step before S-LISTEN is done
## Evidence
Trigger: an S-LISTEN METRICS stem is above -80 dB (plan/GATES.md G-005). Eleven of the twelve stems are within the limit; one is not.

- Run: https://github.com/qualitycoding/pedal-designer/actions/runs/49946518696, job https://github.com/qualitycoding/pedal-designer/actions/runs/49946518696/job/153947525821 (ubuntu-24.04 hosted runner; the log does not print the CPU class). Step "Build the evidence", `make_listen_cands.py` exit 3.
- Measured: rms error of the exported engine's render (8x, BDF2) against the ngspice reference, threshold -80.0 dB, capped steps 0.0000 % on every stem:

| stem | rms error (dB) | within -80 dB |
|---|---|---|
| clipper-arpeggio | -106.0 | yes |
| clipper-lead | -103.2 | yes |
| clipper-low-e-chug | -99.7 | yes |
| clipper-melody | -103.3 | yes |
| clipper-open-chord | -115.6 | yes |
| clipper-palm-riff | -99.6 | yes |
| rc2-arpeggio | -88.5 | yes |
| **rc2-lead** | **-77.1** | **NO** |
| rc2-low-e-chug | -89.6 | yes |
| rc2-melody | -85.5 | yes |
| rc2-open-chord | -92.6 | yes |
| rc2-palm-riff | -88.1 | yes |

- Diagnosis (one attempt, as the decision rule allows): the figure is the truncation error of the method, not a defect. `tools/listen/bdf2_model.py` solves rc2 with BDF2 at the engine's step (1/(8 x 48000) s, the engine's linear input interpolation and per-sample averaging) and compares it with the exact response (first-order hold, exact for the piecewise-linear input). It predicts -77.5, -88.5, -90.1, -85.8, -93.0 and -89.0 dB for lead, arpeggio, low-e-chug, melody, open-chord and palm-riff; the measured figures against ngspice are within 0.9 dB of these on every stem. So the engine does what BDF2 at 8x does and the ngspice reference is accurate. rc2-lead fails because its output is quiet (rms 0.0014, the phrase has the most high-frequency energy, and rc2 is a low-pass) while the error grows with the square of frequency. The frozen input of T-011 gives -116.75 dB at 8x (research/spikes/sp02-reference-pipeline/errors.json); the premortem round 5 adversarial report (research/rounds/r5-adversarial-report.md) warned that a -80 dB gate on real material could be consumed by BDF2 discretisation error.
- Two earlier builds of this evidence failed for other reasons that are mine and are fixed: a relative path in the harness compile (run 49926022622, lesson L-20261217T001500Z), and phrases that began at a non-zero sample so that the references and the engine started with different capacitor charge (run 49939949259, lesson L-20261217T010000Z).
- Not done to make the number pass: I have not changed the phrase, the reference's tolerances or the engine's step. A different phrase would hide the figure rather than remove it.
## Questions
1. Accept the measured figure (rc2 on the lead phrase at -77.1 dB; the other eleven stems within the limit) for version 1 as a recorded risk? If so the listening bundle carries all twelve pairs, METRICS.md shows the stem as above the limit, and the listening questions go ahead.
2. Or change the threshold (the owner's decision under Rule 14), for example -75 dB for the listening stems?
3. Or rescope (for example drop the lead phrase for rc2, or raise the engine's oversampling in a later version)?

My reading: question 1. The error is -77 dB on the quietest, brightest phrase through a circuit that is a low-pass, and the model shows it is the intended method's accuracy at 8x; the listening test judges the sound, and a difference 77 dB below the signal is not what it can hear. It is your decision.
## Allowed responses
`accept-as-risk`, `relax: <test-id> <new-threshold> <reason>`, `rescope: <text>`, `stop`.
## Response
- Response: accept-as-risk
- Given by: repository owner, 2026-12-17 08:12 (Europe/London), via chat
- Verbatim: "Accept as risk"
- Recorded by: implementer, this commit
- Consequence: R-LISTEN-01 in DEVIATIONS.md; ci/listen_accepted.txt names rc2-lead; no `ci/accepted_red.txt` entry (plan/GATES.md G-005, S-LISTEN case); the pull request lists the risk.
