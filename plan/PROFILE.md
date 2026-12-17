# Profile

- Active profiles: `software`
- Mode flags: `audio = true`; `courseware = false`; `software.deploys = false`; `math.exploration` not applicable
- Environment class: `stable` (0.1 evidence in `.checkpoints/state.json`)
- Rigour: `standard` (A-013)
- Project nature: `hobby` (A-012)
- Integration route: `pull-request`, default branch `main` (A-014)

## Protocol files read

| File | Version (first line) | Commit of qualitycoding/skills |
|---|---|---|
| protocols/planning-protocol.md | core v4.0 | 43f439531341b8a2f1168d195572d4a8961d4dff |
| protocols/modules/software-ci.md | v1.0 | same |
| protocols/modules/audio.md | v1.0 | same |

Modules not read, with the reason: `math.md` (math inactive), `computational.md` (computational inactive), `figures.md` (neither computational nor publication), `publication.md` (inactive), `courseware.md` (flag false), `ephemeral.md` (environment class stable).

Skills read because the protocol, a module or a promoted R0 lesson names them: audio-blind-listening-validation, mutation-testing-in-ci, ci-gate-must-be-able-to-fail, audio-dsp-verification, claims-need-evidence, frozen-test-integrity, plan-record-integrity, tests-must-detect-realistic-defects, plan-external-dependency-probe, git-push-access-and-credentials, verify-before-reporting, proper-english, timeless-skill-writing.

## Tier map (0.2)

| Tier | Model | Note |
|---|---|---|
| T1 | fable | Agent tool model option; capacity unverified (L-20261119T150000Z) |
| T2 | opus | the planning agent's own model (Opus 5.5); capacity unverified |
| T3 | sonnet | capacity unverified |
| T4 | haiku | capacity unverified |

Fallback when a fresh-context agent cannot run (429 or no output): retry once after the stated reset; then a disclosed separated pass by the planning agent, recorded as a tier substitution in `state.json`.

## Not applicable sections

2A, 2C, 2D, 0.3.3, 0.3.4, 0.3.5, R2b, 1.5, 3.4 `[computational]` item, 3.11, `plan/OPERATIONS.md`, [`research/NOVELTY.md`](https://github.com/qualitycoding/pedal-designer/tree/gen-20261210T175941Z-pedal-designer/research/NOVELTY.md), `math/`, `figures/`, `manuscript/`, G-001 (math/computational inactive).
