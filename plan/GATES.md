# Human gates

The implementer writes each gate record from the template in HANDOFF.md ("Gate record"), commits and pushes it, reports its path and questions in chat, and waits. Only the allowed responses count; silence is never consent. While halted, steps that do not depend on the gate may continue, but never an external or irreversible action.

## G-002 External or irreversible action
- Blocks: the action asked for. Continues meanwhile: every planned step.
- Trigger: any step that would publish a release, upload built binaries anywhere public (this repository is public, so workflow artifacts containing plug-in binaries count; lesson L-20261015T090000Z), push to a store other than those in A-015, or change repository settings. The plan contains no such step: version 1 ships source only (A-018). The gate exists so that a request outside the plan halts instead of proceeding.
- Evidence bundle: what would be published, where, and its licence notices.
- Questions: 1. May this action be taken, exactly as described?
- Allowed responses: `proceed`, `stop`.
- Branches: `proceed` -> take the action and record it in EXECUTION_LOG.md; `stop` -> record and continue without it.
- Note: CI artifacts uploaded by the plan hold only JUnit XML and text logs, never plug-in binaries.

## G-003 Lessons and knowledge push (S-KNOW)
- Trigger: S-KNOW.
- Blocks: the pushes of S-KNOW. Continues meanwhile: none (it is the last step).
- Evidence bundle: the list of lessons and knowledge items to push (IDs, titles, tags), the source register on its own line with its source count and the number of rows whose licence is unknown or none stated.
- Questions: 1. Push lessons to qualitycoding/Lessons and knowledge to qualitycoding/knowledge?
- Allowed responses: `push-to-proposed`, `push-to: <lesson-target> [knowledge-target]`, `do-not-push`.
- Branches: as protocol 3.7.2 (restated in HANDOFF.md).

## G-004 Plug-in shell fallback
- Blocks: S-009, S-010 and everything after them. Continues meanwhile: S-005 to S-008.
- Trigger: S-004 fails to build or validate the iPlug2 VST3 on a runner after following the plan/ENVIRONMENT.md iPlug2 package list (D-004 rule).
- Evidence bundle: the CI log excerpts with the head SHA; the dependency list used; a DPF template build result if one was tried.
- Questions: 1. Switch the export shell to DPF (ISC-style licence), keeping every other decision? 2. Or, when only pluginval's editor tests fail headless, run them under a software OpenGL (Mesa llvmpipe) on that runner? 3. Or drop the failing platform from version 1?
- Allowed responses: `use-dpf`, `use-software-gl`, `drop-platform: <linux|windows>`, `stop`.
- Branches: `use-dpf` -> amend D-004 and S-010 through the amendment machinery (2E.4) before S-010; `use-software-gl` -> amend D-016 and the CI pluginval step the same way (strictness unchanged, no test skipped); `drop-platform` -> amend A-004, D-012 and the CI matrix the same way; `stop` -> write BLOCKED.md.

## G-005 Numeric target missed
- Blocks: the step that owns the failing test and S-INTEGRATE. Continues meanwhile: every step that does not depend on the owning step.
- Trigger: T-010, T-011, T-022, T-023, T-029, T-030, T-031 or T-032 misses its frozen threshold after the decision rule's single optimisation or diagnosis attempt; or T-012 fails only through a `BENCH_FAILED` problem (PM6-04); or an S-LISTEN METRICS stem is above -80 dB (accept route for that case: an R-### in DEVIATIONS.md, with no `accepted_red` entry; AA-52).
- Evidence bundle: per circuit and per runner (OS, CPU class from the job log, core count) the measured figure against the threshold, the diagnosis, and for parity misses the first diverging sample and its capped-step count.
- Questions: 1. Accept the measured figure for version 1 as a recorded risk? 2. Or change the threshold (the owner's decision under Rule 14)? 3. Or rescope (for example drop a circuit from the parity set)?
- Allowed responses: `accept-as-risk`, `relax: <test-id> <new-threshold> <reason>`, `rescope: <text>`, `stop`.
- Branches: `accept-as-risk` -> R-### in DEVIATIONS.md, the failing testcases (by node id, never a whole test id) go into ci/accepted_red.txt with this gate record, and are listed in the pull request; `relax`/`rescope` -> amendment (2E.4): the planning agent changes the frozen test and re-freezes, the implementer never does; `stop` -> BLOCKED.md.
- Round limit: 2 rounds per test; a third needs `override-round-limit: <reason>`.

## G-LISTEN Listening gate (S-LISTEN)
- Blocks: S-INTEGRATE, S-RETRO, S-KNOW. Continues meanwhile: none.
- Trigger: S-LISTEN step 8.
- Evidence bundle (the key branch `evidence/G-LISTEN-key` is not linked; D-018): `https://github.com/qualitycoding/pedal-designer/archive/<evidence commit SHA>.zip` (PM6-07) and per-file raw URLs; build/listen/METRICS.md (candidate against reference rms error per stem); SHEET.md; the list of demos.
- Questions:
  0. Can you build on your computer (.NET 10 with NuGet access, CMake, a C++ compiler, git, a DAW)? If not, answer with `proceed-without-build` instead of `proceed` (D-018; AA-42).
  1. For pairs 01 to 12, which side, A or B, is the reference (letters in order)?
  2. Do the demos sound like real pedals: the TS-9 as a mild overdrive, the Fuzz Face as a fuzz? Which, if any, sound off, and how?
  3. In the pot-sweep demos, does each knob change the sound smoothly across its range, with a taper that feels right, and without zipper noise or crackle?
  4. In the TS-9 demo with a jumped pot, is there a click or thump at 2 s?
  5. Is there a thump or noise at the very start of any demo?
  7. Does each exported pedal sound like the same circuit in the editor's live preview (PM2-01)?
  6. Build `TS9Export` locally with `pd export build` (no binary is published) and play it in your DAW at 44.1 kHz and at 48 kHz with Drive and Level moved to extremes, stopping and starting the transport a few times: does it sound the same at both rates, with no thump or drop-out on start and stop? (PM-18)
- Pass condition (frozen): at most 8 of 12 pairs correct, and no demo answer that names a defect, unless the response accepts it.
- Allowed responses: `proceed`, `proceed-without-build` (as `proceed`, recording Q6 and Q7 as "not asked" and an R-### in DEVIATIONS.md), `iterate: <notes>`, `proceed-with-rescope: <text>`, `stop`.
- Branches: `proceed` -> S-INTEGRATE; `iterate` -> the skill's iterate procedure, new seed, rebuild, next round; `proceed-without-build` -> record Q6 and Q7 as "not asked" and an R-### in DEVIATIONS.md, then S-INTEGRATE; `proceed-with-rescope` -> record the rescope in DEVIATIONS.md, then S-INTEGRATE; `stop` -> BLOCKED.md.
- Round limit: 3 rounds; after round 3, escalate with the residual differences and accept only `proceed-with-rescope`, `stop`, or `override-round-limit: <reason>` (lesson L-20261106T180500Z: the extension route is frozen with the cap).

## G-INT
Not defined: the integration route is `pull-request` (A-014).

## G-001
Not applicable: neither `math` nor `computational` is active.
