# Listening candidates against their references

rms error of the exported engine's render against the ngspice reference (frozen limit: at most -80 dB), and the fraction of
Newton steps that hit the iteration cap (the engine's own report, --report-capped).

| stem | rms error (dB) | capped steps (%) | within -80 dB |
|------|----------------|------------------|---------------|
| clipper-arpeggio | -106.0 | 0.0000 | yes |
| clipper-lead | -103.2 | 0.0000 | yes |
| clipper-low-e-chug | -99.7 | 0.0000 | yes |
| clipper-melody | -103.3 | 0.0000 | yes |
| clipper-open-chord | -115.6 | 0.0000 | yes |
| clipper-palm-riff | -99.6 | 0.0000 | yes |
| rc2-arpeggio | -88.5 | 0.0000 | yes |
| rc2-lead | -77.1 | 0.0000 | NO, accepted (R-LISTEN-01) |
| rc2-low-e-chug | -89.6 | 0.0000 | yes |
| rc2-melody | -85.5 | 0.0000 | yes |
| rc2-open-chord | -92.6 | 0.0000 | yes |
| rc2-palm-riff | -88.1 | 0.0000 | yes |

Worst stem: -77.1 dB.

## Pair fit with the skill's default clips (1 s, -23 dBFS rms; seed 1), for the record (DEV-017)

| pair | stem | stem gap (dB) | clip vs reference stem (dB) | clip vs candidate stem (dB) | margin (dB) | T-070 |
|---|---|---|---|---|---|---|
| pair-01 | clipper-low-e-chug | -99.7 | -126.3 | -115.9 | 10.4 | ok |
| pair-02 | rc2-melody | -86.8 | -126.3 | -85.3 | 41.0 | ok |
| pair-03 | clipper-lead | -103.3 | -125.9 | -119.4 | 6.5 | ok |
| pair-04 | clipper-open-chord | -116.7 | -126.3 | -121.2 | 5.1 | skipped (stems identical at 24 bits) |
| pair-05 | rc2-open-chord | -93.3 | -126.4 | -91.4 | 34.9 | ok |
| pair-06 | clipper-melody | -103.3 | -126.0 | -120.2 | 5.8 | FAIL |
| pair-07 | rc2-arpeggio | -89.0 | -126.2 | -88.4 | 37.9 | ok |
| pair-08 | clipper-palm-riff | -99.7 | -126.6 | -114.1 | 12.5 | ok |
| pair-09 | rc2-low-e-chug | -90.0 | -126.0 | -90.0 | 36.0 | ok |
| pair-10 | clipper-arpeggio | -106.1 | -126.2 | -121.3 | 5.0 | FAIL |
| pair-11 | rc2-palm-riff | -88.9 | -125.6 | -90.3 | 35.3 | ok |
| pair-12 | rc2-lead | -79.6 | -126.3 | -79.8 | 46.5 | ok |

## Pair fit of the written bundle (3 s clips, seed 1)

| pair | stem | stem gap (dB) | clip vs reference stem (dB) | clip vs candidate stem (dB) | margin (dB) | T-070 |
|---|---|---|---|---|---|---|
| pair-01 | clipper-low-e-chug | -99.7 | -125.6 | -100.0 | 25.6 | ok |
| pair-02 | rc2-melody | -86.8 | -126.3 | -87.0 | 39.3 | ok |
| pair-03 | clipper-lead | -103.3 | -126.2 | -104.3 | 21.9 | ok |
| pair-04 | clipper-open-chord | -116.7 | -126.3 | -116.5 | 9.8 | skipped (stems identical at 24 bits) |
| pair-05 | rc2-open-chord | -93.3 | -126.3 | -92.8 | 33.4 | ok |
| pair-06 | clipper-melody | -103.3 | -126.2 | -104.2 | 21.9 | ok |
| pair-07 | rc2-arpeggio | -89.0 | -126.3 | -88.7 | 37.6 | ok |
| pair-08 | clipper-palm-riff | -99.7 | -126.3 | -100.0 | 26.3 | ok |
| pair-09 | rc2-low-e-chug | -90.0 | -126.3 | -90.0 | 36.3 | ok |
| pair-10 | clipper-arpeggio | -106.1 | -126.3 | -107.0 | 19.3 | ok |
| pair-11 | rc2-palm-riff | -88.9 | -126.1 | -89.6 | 36.5 | ok |
| pair-12 | rc2-lead | -79.6 | -126.3 | -79.4 | 46.9 | ok |

## Emitted projects

sha256 over each emitted project's sorted file list and contents (tools/listen/hash_exports.py):

| circuit | name | sha256 |
|---------|------|--------|
| clipper | ListenClipper | 0c596015934ebd148f59df82a7406a7d63838e30d6a7db504022aa862a2895be |
| rc2 | ListenRcTwo | 8fc191aaf85eaaa01762397fa1fb538655adcd9459db78b1b1eb596bc781c7f3 |
| ts9 | DemoTsNine | 1e7b27731cd02d60648ba3cacbe12de0b6a1af791bf69c0bfc7248d4b212e691 |
| fuzz_face | DemoFuzzFace | 825fe67ac6bfd812cc52d6104fb517c6375706c22dc103adbe2d54ea074d2d13 |
