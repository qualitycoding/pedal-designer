# Retrospective: pedal-designer, run impl-20261210T175941Z

Written at S-RETRO, 2026-12-17, from the records at the commit d86714ea7e1ac0df3d3b77828edc46ff32910b72 (branch `pre-integrate-20261210T175941Z`) plus the pull request https://github.com/qualitycoding/pedal-designer/pull/1. **Tier substitution (disclosed):** the plan asks for a fresh-context T2 agent after a T4 digest; this session may not start another agent (lesson L-20261119T150000Z), so the digest was collected and the questions answered by the implementer in one separated pass over the records. Nothing was re-run and no deliverable was changed; DEV-019 below is recorded here because the implementation branch takes no more commits after S-INTEGRATE.

## Implementation results
- Code review (`reviews/CODE_REVIEW.md`, `[software]`): 11 findings, 0 Critical, 0 High, 2 Medium, 6 Low, 3 Info; 5 fixed (CR-001 to CR-005), 5 accepted as R-REV-01 to R-REV-05, 1 gap named.
- Adversarial review (`reviews/ADVERSARIAL_REVIEW.md`): 4 breaks confirmed (A-001 High, A-002 Medium, A-003 Low, A-004 Medium), all fixed with tests; none open.
- Mutation score: not applicable, S-MUTATE was omitted by D-013.
- Listening gate: G-LISTEN round 1 of 3, `proceed-without-build`; 7 of 12 pairs correct (chance 6, p = 0.39); no demo defect named. One stem above the -80 dB limit, accepted as R-LISTEN-01.
- Frozen suite: every testcase passes on ubuntu-24.04 and windows-2022 at the pull request head (1d1de44); `ci/accepted_red.txt` is empty.

## 1. What went wrong, and what was corrected
Every correction below has a lesson.
- Frozen fixtures that were not well-formed XML (TC-001, DEV-008, approved by the owner): L-20261216T200100Z-measure-a-plan-premise-before-writing-its-test.
- Windows `git status` of a fresh SDK clone is not clean: L-20261216T200000Z. CI variable set on one OS only: L-20261211T182900Z. Headless plug-in editor needs a GL context (G-004, DEV-006): L-20261211T173500Z.
- Page input before ready, and `hidden` overridden by CSS: L-20261216T213000Z. A warning that could only be tested with the real generated engine: L-20261216T184500Z.
- A server operation without the CLI's input checks, and numbers from outside without NaN, range and size checks (CR findings, A-001 to A-004): L-20261216T224000Z, L-20261216T231500Z; fact K-20261216T231600Z.
- Seven evidence builds for S-LISTEN: relative paths (L-20261217T001500Z), phrases starting at a non-zero sample (L-20261217T010000Z; fact K-20261217T160700Z), the rc2 stem at -77.1 dB (G-005; L-20261217T160300Z; fact K-20261217T021500Z), the bundle check on near-identical clipper pairs (DEV-017; L-20261217T114500Z, L-20261217T160400Z; fact K-20261217T160500Z), a branch-name clash in the publish job (L-20261217T123000Z), and a producer whose output was not kept (L-20261217T160600Z).
- A tag push refused by the session's proxy (DEV-018): L-20261217T160100Z. A short sha quoted wrongly in a status message: L-20261217T160200Z.

## 1a. Execution log, deviations and the environment table
- `EXECUTION_LOG.md` has one row per step attempt: S-000 to S-013 (S-004 and S-007 twice: blocked, then pass), S-REVIEW, S-ADVERSARIAL and S-LISTEN (blocked at G-LISTEN, then pass). The S-INTEGRATE and S-RETRO rows are written on this branch.
- `DEVIATIONS.md` holds DEV-001 to DEV-018, R-LISTEN-01 and R-LISTEN-02 (DEV-018 is on the implementation branch only).
- Diff of the implementation branch's workflows and manifests against `plan/ENVIRONMENT.md`: every action pin, runner label (`ubuntu-24.04`, `windows-2022`), .NET (10.0.x), Node (22) and Python (3.12) setting agrees with the table, and tests/requirements.txt agrees. Unexplained differences:
  - **DEV-019 (found at S-RETRO):** `PedalDesigner.Export.Tests` references Microsoft.NET.Test.Sdk 17.14.1, xunit 2.9.3 and xunit.runner.visualstudio 3.1.4. The plan creates the project (S-009 action 0z) but pins no versions, and no deviation was written. Lesson L-20261217T160000Z. The pull request description carries this entry.
  - `actions/download-artifact` v7.0.0 is not in the table; it is recorded as DEV-015.
  - `SpiceForge.csproj` (an `InternalsVisibleTo`), `SpiceForgeServer.csproj` (two project references) and `SpiceForgeWebUI/package.json` (a `test:pedal` script) differ from upstream; all follow from planned steps (S-003, S-009, S-012) and add no package.

## 2. What was overlooked
- S-000 probed a branch and its deletion but not a tag push or a pull request through the REST route (L-20261217T160100Z).
- No step rehearsed the long evidence workflow; six of seven builds failed after the 40 to 70 minute reference producer had finished (L-20261217T160600Z, L-20261217T123000Z).
- The frozen bundle check was rehearsed on gaps measured over a whole stem, not inside a clip (L-20261217T160400Z).
- The accuracy limit was measured on one input and applied to twelve (L-20261217T160300Z).

## 3. Lessons loaded in R0 that were not applied or that recurred
Twelve lessons of this run name a `recurrence_of`. Those recorded during implementation: L-20261217T160000Z (package pins chosen without a lookup record, recurrence of L-20261210T185000Z), L-20261217T160100Z (of L-20261210T182100Z) and L-20261217T160400Z (of L-20261217T114500Z, itself a repeat of the "rehearse with the smallest real difference" theme in L-20261216T200100Z). The first two were failures to apply a rule written for a neighbouring case, not for this one.

## 4. New facts about the Subject not yet knowledge items
K-20261217T160500Z (24-bit rounding floor limits what a pair check can separate), K-20261217T160700Z (an ngspice transient starts from the source's first value), K-20261217T021500Z (BDF2 at 8x on rc2, written during S-LISTEN).

## 5. Sources missing from the register or listed with an unread licence
Added to the register (K-20261210T200000Z-source-register-pedal-designer): row 30 mesa-dist-win 26.2.4, row 31 actions/download-artifact v7.0.0, row 32 the ngspice runs. Licences never read from the source: rows 26 to 31 (read only or used by CI without reading); row 30 must be read before any binary is published.

## 6. Protocol performance

| Measure | Value |
|---|---|
| Protocol core and module versions; rigour level | core v4.0 (HANDOFF.md); profile `software`, mode flag `audio`; rigour `standard` (A-013) |
| Research rounds run; the round in which the last new load-bearing claim appeared | 3 rounds plus the round-5 adversarial report; round 3 produced no new load-bearing claim, the last ones came with the round-5 adversarial report ("New load-bearing facts the plan must know") |
| Cold-read passes; items found in each | 5 passes: 40, 14, 6, 4, 3 items; the 3 of pass 5 were carried as R-001 to R-003 |
| Pre-mortem rounds; new Critical and High per round; mitigations added | 6 rounds (round 6 granted by the owner, `override-round-limit` at GATE-PREMORTEM-r1); rows with Critical / High: 7/8, 7/4, 3/3, 5/3, 4/4, 1/3 (new and residual; 29, 21, 15, 15, 18, 10 findings); 138 register entries (R-001 to R-138), each with a test, step, gate or decision |
| Assumption-audit verdicts | 63 items over 4 passes: 36 confirmed, 11 falsified, 16 unverifiable |
| Implementation halts, amendments and DEVIATIONS.md entries | 0 halts (no BLOCKED.md); 1 test challenge (TC-001) and 3 amendment requests (AR-001 to AR-003); 19 deviations (DEV-001 to DEV-019) and 2 accepted gate risks (R-LISTEN-01, R-LISTEN-02) |
| Rounds at each gate | pre-mortem 2 gate records (owner override of the round limit once); G-004 1; G-005 1; G-LISTEN 1 of 3; G-003 pending |
| Problems first found during implementation, each with the planning phase that should have caught it | TC-001 fixtures not well-formed (frozen-suite writing; L-20261216T200100Z); NaN and range inputs (A-001 to A-003, found by S-ADVERSARIAL as designed); rc2 stem at -77.1 dB (foreseen in pre-mortem round 5, answered by a gate and not a prediction; L-20261217T160300Z); T-070 on clipper pairs (frozen-test design; L-20261217T160400Z); tag push refused (S-000 probes; L-20261217T160100Z); unrecorded packages (deviation rule; L-20261217T160000Z); long evidence builds not rehearsed (L-20261217T160600Z) |
| Planning checks that found nothing in this run | the `deps` job (no vulnerable package, only outdated ones); 36 of 63 assumption-audit items confirmed; frozen hygiene tests T-080 to T-082 never failed on the final workflows |

Answers (five lines):
1. Prevented a real problem: the frozen suite with its manifest (held back the TC-001 fix until the owner approved it), S-ADVERSARIAL (A-001, a NaN reaching the engine) and G-005 (stopped the -77.1 dB stem for a decision).
2. Cost effort and found nothing: the `deps` job and the hygiene tests this run; neither is grounds for removal, the count is recorded here.
3. A problem with no rule: an unrehearsed 70 minute workflow (L-20261217T160600Z, proposed wording there), a limit applied to a new input class (L-20261217T160300Z) and a frozen check on a derived signal (L-20261217T160400Z).
4. Each of the three proposals is the prevention rule of its `kind:protocol` lesson.
5. The tag push and the missing deviation entry are `kind:process` lessons (L-20261217T160100Z, L-20261217T160000Z).
