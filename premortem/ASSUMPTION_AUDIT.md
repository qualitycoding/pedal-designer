# Assumption audit (protocol 4.7)

Three passes by fresh-context T2 auditors (opus), 2026-12-11, the maximum for rigour standard. The pass reports are research/audit/pass-1.md to pass-3.md. Mapping: the auditor's SUPPORTED is `confirmed`, CONTRADICTED is `falsified`, UNSUPPORTED is `unverifiable`. AA-17 is falsified rather than unverifiable, because upstream build.yml shows the opposite.

All amendments are recorded in D-018 and the edits cited in the pass files. Under 4.7 item 4, the amended steps should get one more pre-mortem round. The pre-mortem bound (5) was already spent, so this is listed as a residual risk (R-098) for owner sign-off.

| Item | Premise | Verdict | Evidence / IDs |
|---|---|---|---|
| AA-01 | runner labels and VS 2022 | confirmed | checked by auditor (pass-1 table) |
| AA-02 | action SHAs | confirmed | checked by auditor (pass-1 table) |
| AA-03 | SpiceForge/LiveSPICE/ComputerAlgebra pins | confirmed | checked by auditor (pass-1 table) |
| AA-04 | iPlug2 out-of-tree CMake | confirmed | checked by auditor (pass-1 table) |
| AA-05 | SDK tag and submodules | confirmed | checked by auditor (pass-1 table) |
| AA-06 | pluginval asset hashes | confirmed | checked by auditor (pass-1 table) |
| AA-07 | pluginval flags and strings | confirmed | checked by auditor (pass-1 table) |
| AA-08 | pluginval editor tests headless | unverifiable | R-099; mitigation per pass-1 fix |
| AA-09 | nuget reachable only from CI | confirmed | checked by auditor (pass-1 table) |
| AA-10 | annotations readable without token | confirmed | checked by auditor (pass-1 table) |
| AA-11 | api.github.com fallback | unverifiable | R-100; mitigation per pass-1 fix |
| AA-12 | implementer push access | confirmed | checked by auditor (pass-1 table) |
| AA-13 | workflow-scope push | unverifiable | R-101; mitigation per pass-1 fix |
| AA-14 | GITHUB_TOKEN push of evidence branch | unverifiable | R-102; mitigation per pass-1 fix |
| AA-15 | Python pins on 3.12 | confirmed | checked by auditor (pass-1 table) |
| AA-16 | ngspice 42 on 24.04 | confirmed | checked by auditor (pass-1 table) |
| AA-17 | Linux whole-solution build | falsified | L-20261211T120100Z-upstream-ci-scope-assumed; K-20261211T120202Z; D-018 / pass-1 fix |
| AA-18 | one iPlug2 package list | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; D-018 / pass-1 fix |
| AA-19 | SDK fetch route | falsified | L-20261211T120100Z-upstream-ci-scope-assumed; K-20261211T120200Z; D-018 / pass-1 fix |
| AA-20 | bundle layout and SDK-missing skip | confirmed | checked by auditor (pass-1 table) |
| AA-21 | OnReset callers | confirmed | checked by auditor (pass-1 table) |
| AA-22 | no main-thread engine work | falsified | L-20261211T120100Z-upstream-ci-scope-assumed; K-20261211T120201Z; D-018 / pass-1 fix |
| AA-23 | 32-byte parameter names | confirmed | checked by auditor (pass-1 table) |
| AA-24 | upstream line references | confirmed | checked by auditor (pass-1 table) |
| AA-25 | settings-folder test redirect | unverifiable | R-103; mitigation per pass-1 fix |
| AA-26 | renderer defaults | confirmed | checked by auditor (pass-1 table) |
| AA-27 | CappedSteps and LastStepForTesting | confirmed | checked by auditor (pass-1 table) |
| AA-28 | server API public; flags | confirmed | checked by auditor (pass-1 table) |
| AA-29 | pd.dll runtime setup | unverifiable | R-104; mitigation per pass-1 fix |
| AA-30 | Validate dynamic baseline | unverifiable | R-105; mitigation per pass-1 fix |
| AA-31 | fixtures verbatim | confirmed | checked by auditor (pass-1 table) |
| AA-32 | Fuzz Face stable | unverifiable | R-106; mitigation per pass-1 fix |
| AA-33 | fixture topology vs netlists | confirmed | checked by auditor (pass-1 table) |
| AA-34 | thermal voltage | confirmed | checked by auditor (pass-1 table) |
| AA-35 | -80 dB reachable | confirmed | checked by auditor (pass-1 table) |
| AA-36 | C++/C# parity -100 dB | unverifiable | R-107; mitigation per pass-1 fix |
| AA-37 | harness and render DC agree | unverifiable | R-108; mitigation per pass-1 fix |
| AA-38 | A-016 budget met on runners | unverifiable | R-109; mitigation per pass-1 fix |
| AA-39 | 1 s bench measures blocks | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; D-018 / pass-1 fix |
| AA-40 | blind-pair script interface | confirmed | checked by auditor (pass-1 table) |
| AA-41 | listener stays blind | unverifiable | R-110; mitigation per pass-1 fix |
| AA-42 | owner can build locally | unverifiable | R-111; mitigation per pass-1 fix |
| AA-43 | A-008 promotion met | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; D-018 / pass-1 fix |
| AA-44 | Proceed adopts defaults | confirmed | checked by auditor (pass-1 table) |
| AA-45 | accepted_red starts with all testcases | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; D-018 / pass-1 fix |
| AA-46 | 180-minute polling enough | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; D-018 / pass-1 fix |
| AA-47 | planning agent available for amendments | unverifiable | R-112; mitigation per pass-1 fix |
| AA-48 | JUnit classnames | confirmed | checked by auditor (pass-1 table) |
| AA-49 | manifest coverage | confirmed | checked by auditor (pass-1 table) |
| AA-50 | frozen tests fail, not skip | confirmed | checked by auditor (pass-1 table) |
| AA-51 | demo fade setting | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; D-018 / pass-1 fix |
| AA-52 | METRICS stem halts at G-005 | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; D-018 / pass-1 fix |
| AA-53 | register reflects design | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; D-018 / pass-1 fix |
| AA-54 | reset matches fresh instance | unverifiable | R-113; mitigation per pass-1 fix |
| AA-55 | skills scripts licence | confirmed | checked by auditor (pass-1 table) |
| AA-56 | main at 0b58437 | confirmed | checked by auditor (pass-1 table) |
| AA-57 | upstream .gitignore | confirmed | checked by auditor (pass-1 table) |
| AA-58 | annotation limits | unverifiable | R-114; mitigation per pass-1 fix |
| AA-59 | 47 ids / 99 testcases | confirmed | checked by auditor (pass-1 table) |
| AA-60 | Windows toolchain detection | confirmed | checked by auditor (pass-1 table) |
| AA-61 | Quantity.Parse lacks RKM | confirmed | checked by auditor (pass-1 table) |
| AA-62 | iPlug2 zlib, NanoVG zlib | confirmed | checked by auditor (pass-1 table) |
| AA-63 | TSan needs setarch -R | confirmed | checked by auditor (pass-1 table) |
| P2-01 | blindness breaks T-070 | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P2-02 | key route | unverifiable | R-115; amended (pass file) |
| P2-03 | cannot-build response | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P2-04 | G-004 options | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P2-05 | settings test inverted | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P2-06 | render non-finite / recoveries | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P2-07 | pre-flight bench on faulty circuits | unverifiable | R-116; amended (pass file) |
| P2-08 | probe branch vs lesson | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P2-09 | render DC output | unverifiable | R-117; amended (pass file) |
| P2-10 | OnReset allocation | unverifiable | R-118; amended (pass file) |
| P2-11 | Validate baseline step | unverifiable | R-119; amended (pass file) |
| P2-12 | A-008 owner notice | unverifiable | R-120; amended (pass file) |
| P2-13 | queue time | unverifiable | R-121; amended (pass file) |
| P2-14 | register edits | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P2-15 | stale SDK clause | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P2-16 | slnf | unverifiable | R-122; amended (pass file) |
| P2-17 | AA-14 remedy | unverifiable | R-123; amended (pass file) |
| P3-C1 | settings test cannot fail | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P3-C2 | recoveries undefined | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P3-C3 | proceed-without-build branch | falsified | L-20261211T120000Z-late-amendments-contradict-other-files; amended (pass file) |
| P3-U1 | OnReset not callable in bench | unverifiable | R-124; amended (pass file) |
| P3-U2 | baseline step missing | unverifiable | R-125; amended (pass file) |

Totals: confirmed = 36, falsified = 22, unverifiable = 27.
