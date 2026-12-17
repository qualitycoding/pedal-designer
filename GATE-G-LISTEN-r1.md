# GATE G-LISTEN (round 1 of 3)
- Status: ANSWERED
- Opened: 2026-12-17, step S-LISTEN, evidence commit 44882fcf29472e81dbe7307b2ba92935a9c4f7ec on branch evidence/G-LISTEN (this record is committed on the implementation branch afterwards)
- Blocks: S-INTEGRATE, S-RETRO, S-KNOW
- Continues meanwhile: none
- Pairs seed: 1 (the next round uses a new seed)
## Evidence
- Everything to listen to, in one download: https://github.com/qualitycoding/pedal-designer/archive/44882fcf29472e81dbe7307b2ba92935a9c4f7ec.zip (the folders `bundle/` and `demos/` inside it).
- Built by the Listening evidence workflow, run https://github.com/qualitycoding/pedal-designer/actions/runs/50038792348 (build passed T-070 on all twelve pairs; `ci/accepted_red.txt` no longer lists it).
- All twelve pairs, 3 s each, one reference and one plug-in clip, scaled to the same loudness: pair-01 to pair-12, each as A and B.
  - pair-01: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-01-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-01-B.wav
  - pair-02: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-02-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-02-B.wav
  - pair-03: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-03-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-03-B.wav
  - pair-04: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-04-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-04-B.wav
  - pair-05: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-05-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-05-B.wav
  - pair-06: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-06-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-06-B.wav
  - pair-07: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-07-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-07-B.wav
  - pair-08: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-08-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-08-B.wav
  - pair-09: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-09-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-09-B.wav
  - pair-10: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-10-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-10-B.wav
  - pair-11: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-11-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-11-B.wav
  - pair-12: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-12-A.wav and https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/pair-12-B.wav
- The sheet to fill in: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/bundle/SHEET.md
- Accuracy table (METRICS.md at that commit: https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/METRICS.md): the exported engine against the ngspice reference, rms error in dB, limit -80 dB:

| stem | rms error (dB) | capped steps (%) |
|---|---|---|
| clipper-arpeggio | -106.0 | 0 |
| clipper-lead | -103.2 | 0 |
| clipper-low-e-chug | -99.7 | 0 |
| clipper-melody | -103.3 | 0 |
| clipper-open-chord | -115.6 | 0 |
| clipper-palm-riff | -99.6 | 0 |
| rc2-arpeggio | -88.5 | 0 |
| **rc2-lead** | **-77.1** (accepted risk R-LISTEN-01, gate G-005, your answer `accept-as-risk`) | 0 |
| rc2-low-e-chug | -89.6 | 0 |
| rc2-melody | -85.5 | 0 |
| rc2-open-chord | -92.6 | 0 |
| rc2-palm-riff | -88.1 | 0 |

- **Please listen before you open METRICS.md.** In round 1 the bottom of that file lists the pair-fit tables, which say which stem (clipper or rc2, and which phrase) each pair was made from. They never say which side is the reference, but they are more than you need to know before you answer question 1. From round 2 they are kept on the key branch.
- Demos (18, in `demos/`; each made headlessly through the exported TS-9 or Fuzz Face engine with the plug-in's 5 ms pot ramp and no fade-in; the list is https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/LIST.md):
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-01-ts9-low-e-chug.wav (ts9, phrase low-e-chug; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-02-ts9-open-chord.wav (ts9, phrase open-chord; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-03-ts9-melody.wav (ts9, phrase melody; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-04-ts9-palm-riff.wav (ts9, phrase palm-riff; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-05-ts9-arpeggio.wav (ts9, phrase arpeggio; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-06-ts9-lead.wav (ts9, phrase lead; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-07-fuzz_face-low-e-chug.wav (fuzz_face, phrase low-e-chug; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-08-fuzz_face-open-chord.wav (fuzz_face, phrase open-chord; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-09-fuzz_face-melody.wav (fuzz_face, phrase melody; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-10-fuzz_face-palm-riff.wav (fuzz_face, phrase palm-riff; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-11-fuzz_face-arpeggio.wav (fuzz_face, phrase arpeggio; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-12-fuzz_face-lead.wav (fuzz_face, phrase lead; no control moves)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-13-ts9-jump.wav (ts9, phrase open-chord; jump 0 0.2 2.0)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-14-sweep-ts9-drive.wav (ts9, phrase open-chord; sweep 0 0.0 1.0 0.0 4.0)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-15-sweep-ts9-tone.wav (ts9, phrase open-chord; sweep 1 0.0 1.0 0.0 4.0)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-16-sweep-ts9-level.wav (ts9, phrase open-chord; sweep 2 0.0 1.0 0.0 4.0)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-17-sweep-fuzz_face-fuzz.wav (fuzz_face, phrase open-chord; sweep 0 0.0 1.0 0.0 4.0)
  - https://raw.githubusercontent.com/qualitycoding/pedal-designer/44882fcf29472e81dbe7307b2ba92935a9c4f7ec/demos/demo-18-sweep-fuzz_face-volume.wav (fuzz_face, phrase open-chord; sweep 1 0.0 1.0 0.0 4.0)
- Deviations that touch this evidence: DEV-014 (reference output step), DEV-016 (named parameters, a sweep demo per pot), DEV-017 (3 s clips instead of 1 s so that the frozen bundle check can separate the clipper pairs), R-LISTEN-01 (rc2 lead stem).
- The engines of the evidence were built from the implementation branch at commit 7717f1d91d17a5fc834157cb843c83e731286721; \`python tools/listen/hash_exports.py\` at the final head is compared with the hashes in METRICS.md in S-INTEGRATE, and if they differ the evidence is rebuilt and questions 2 to 5 are asked again.
## Questions
0. Can you build on your computer (.NET 10 with NuGet access, CMake, a C++ compiler, git, a DAW)? If not, answer with `proceed-without-build` instead of `proceed`.
1. For pairs 01 to 12, which side, A or B, is the reference (letters in order, for example `ABBA...`)?
2. Do the demos sound like real pedals: the TS-9 as a mild overdrive, the Fuzz Face as a fuzz? Which, if any, sound off, and how?
3. In the pot-sweep demos (14 to 18), does each knob change the sound smoothly across its range, with a taper that feels right, and without zipper noise or crackle?
4. In the TS-9 demo with a jumped pot (13), is there a click or thump at 2 s?
5. Is there a thump or noise at the very start of any demo?
7. Does each exported pedal sound like the same circuit in the editor's live preview?
6. Build `TS9Export` locally and play it in your DAW at 44.1 kHz and at 48 kHz with Drive and Level moved to extremes, stopping and starting the transport a few times: does it sound the same at both rates, with no thump or drop-out on start and stop? To build: with the repository checked out at the head of the implementation branch (.NET 10 SDK, Node.js 22, the toolchain in the README), run `cd SpiceForgeWebUI && npm ci && npm run build && cd ..`, then `dotnet run --project PedalDesigner.Cli -c Release -- export emit tests/fixtures/circuits/ts9.schx --out TS9Export --name TS9Export`, then `dotnet run --project PedalDesigner.Cli -c Release -- export build TS9Export`. No binary is published.
## Frozen pass condition
At most 8 of 12 pairs correct, and no demo answer that names a defect, unless your response accepts it. (Twelve pairs are noisy: a score of 8 or fewer is one in which you could not reliably tell the reference from the plug-in.)
## Allowed responses
`proceed`, `proceed-without-build` (as `proceed`, recording questions 6 and 7 as "not asked" and a risk in DEVIATIONS.md), `iterate: <notes>`, `proceed-with-rescope: <text>`, `stop`. Please give the letters for question 1 and your answers to 2 to 5 (and 6 and 7 if you build) with the response.
## Response
- Response: proceed-without-build
- Given by: repository owner, 2026-12-17 14:53 (Europe/London), via chat; the first message (14:50) held remarks but no allowed response and no letters, and was not taken as one
- Verbatim, first message: "The pairs all sound identical to each other. The demos all sound ok"
- Verbatim, second message: "Aaaaaaaaaaaa" and "Proceed without build"
- Question 0: cannot build locally (hence `proceed-without-build`)
- Question 1: twelve times A. Seed 1. Scored by tools/listen/score_blind.py with the key from evidence/G-LISTEN-key (ccc6f24): **7/12 correct; chance 6; one-sided p = 0.3872**. Pass condition (at most 8 of 12 correct): met; the owner could not tell the reference from the plug-in.
- Questions 2 to 5: the owner's remark is that the demos "all sound ok"; no defect is named (no objection to the sweeps, the jump at 2 s or the start of any demo was raised). Recorded as: no defect named.
- Questions 6 and 7: not asked (R-LISTEN-02 in DEVIATIONS.md).
- Round limit: round 1 of 3 used; no iteration.
- Recorded by: implementer, 2026-12-17

Per-pair scoring output:

```
pair-01: picked A, reference was A -> correct
pair-02: picked A, reference was B -> wrong
pair-03: picked A, reference was A -> correct
pair-04: picked A, reference was B -> wrong
pair-05: picked A, reference was A -> correct
pair-06: picked A, reference was A -> correct
pair-07: picked A, reference was B -> wrong
pair-08: picked A, reference was A -> correct
pair-09: picked A, reference was B -> wrong
pair-10: picked A, reference was B -> wrong
pair-11: picked A, reference was A -> correct
pair-12: picked A, reference was A -> correct
7/12 correct; chance 6; one-sided p = 0.3872
```
