# Prior knowledge (R0)

Lesson store qualitycoding/Lessons @e3ced53f4ee59ee91ee4e3a8f73b48461b2a46f2; knowledge store qualitycoding/knowledge @0c243bd1bade68f09209007b45ca3f9107d57602. Task tags: domain:audio, tech:cpp, tech:vst3, tech:cmake, plus applies:all. 179 lessons matched; 63 skipped (superseded, or promoted to a skill that is installed and read: ci-gate-must-be-able-to-fail, audio-dsp-verification, claims-need-evidence, frozen-test-integrity, plan-record-integrity, tests-must-detect-realistic-defects, plan-external-dependency-probe, git-push-access-and-credentials, juce-plugin-glue-checks); 116 active lessons loaded, read by severity, then most recent first.

## Prevention-rule checklist (used by the cold read and the pre-mortem)

- [Critical] L-20261106T010000Z-verify-blind-references-against-sources: Before any listening round is issued, assert each reference-side clip correlates >= 0.99 with the decoded source recording, and assert the listener-facing sheet contains no side-assignment information; an exact complement of the sealed key means a broken bundle, not a preference. (Rule text taken from the lesson body, which has no "Prevention rule" heading; pre-mortem PM-24.)
- [Critical] L-20261004T150300Z-fixture-cents-reference-undeclared: When a model defines more than one reference value for the same unit (here two different frequencies both called a "reference"), every fixture using that unit must declare which reference it used, and a cheap, dependency-free test must assert the declaration is present before any value-level test runs.
- [High] L-20261128T175500Z-page-wiring-untested-below-pure-helpers: When a success criterion is delivered by page glue code, freeze at least one test that executes the page script itself (a minimal fake DOM is enough, with no dependency) for each degraded condition the criterion allows; helper-level tests are not sufficient.
- [High] L-20261107T213401Z-provider-swap-done-by-annotation-without-re-deriving-the-operating-model: When a provider is swapped, list each assumption the engine makes about its provider (write cost, quota, identity, matching keys, token life, cadence) and re-derive each for the new one. Treat a replan as a new design, not an edit, and review it before presenting it as ready.
- [High] L-20261106T180200Z-reference-fit-before-listening: Run a feature comparison (spectral centroid, band decay, tail level) between references and candidates before round 1; record the mismatches.
- [High] L-20261106T180100Z-frozen-metric-caps-the-property-under-listening: For every frozen numeric target, name the audible property it constrains and the reference value; if the reference breaks the target, escalate before round 1.
- [High] L-20261104T013500Z-plan-evidence-branch-contract-mismatch: Cross-check every generated path and identifier against the frozen adapter assertions before declaring the plan internally consistent.
- [High] L-20261101T041800Z-perf-harness-must-exercise-what-it-reports: For every metric a harness reports, the harness must contain the exercising action (click, key press, call); a `?? 0`/null-fallback on an unexercised metric fails review.
- [High] L-20261015T090000Z-public-repo-artifacts-are-publication: Before adding any upload of built binaries, check the repository's visibility with `gh api repos/<owner>/<repo> --jq .visibility`. For a public repository, treat the upload as publication and gate it behind the external-action gate.
- [High] L-20261009T234100Z-intake-defaults-and-draft-numbers-stated-before-measurement: Before a plan states an equivalence level, a block size or a performance multiple as a requirement, run a spike that measures it on the real engine and cite the spike output file next to the number; until then write the figure as 'unmeasured default'.
- [High] L-20261009T120011Z-numeric-realism-targets-set-before-attainable-range: Set numeric acceptance targets after measuring the old and new implementations once, and say in the plan which targets are expectations rather than gates.
- [High] L-20261008T151500Z-reasoned-expected-value-wrong: Every expected value that results from running an algorithm on an input must be produced by executing the reference implementation on the exact test input. A formula derived by hand is never accepted, even inside the generator script.
- [High] L-20261007T150700Z-regime-selection-per-note: In planning, simulate every (fingering, intended mode) pair with the chosen exciter at default settings and record which mode it locks to; any wrong lock is a decision or a risk before freezing.
- [High] L-20261007T150600Z-control-mapping-formulas-unverified: Every formula in DECISIONS.md that maps a control to model parameters must be run in a planning spike across the control's full range, and its default output must equal the spike's verified operating point.
- [High] L-20261007T150500Z-linear-bore-realism-ceiling: In planning, run a spike of the chosen exciter + resonator on at least 3 notes x 3 dynamics and compare its harmonic levels with the reference recordings using the frozen metric; if the spike misses by more than the threshold, change the architecture (e.g. add nonlinear propagation or radiation filtering) before freezing.
- [High] L-20261007T150400Z-threshold-not-checked-against-reference-spread: Before freezing any reference-comparison threshold, compute the metric on the reference data in a planning spike and show that a single plausible synthetic value (or the reference median itself) passes the frozen criterion.
- [High] L-20261004T162217Z-nonstationary-recording-analysed-as-one-note: Before computing spectra of a reference recording, track pitch and level over time and segment it into stable regions; analyse each region separately and exclude dropouts and transitions.
- [High] L-20261004T162213Z-timbre-invariance-measured-on-whole-chain: Measure pitch-invariance of a nonlinear voice at the nonlinearity's output (harmonic levels relative to the fundamental), separately from the fixed-frequency stages after it; never use whole-chain brightness as the invariant.
- [High] L-20261004T162211Z-frozen-tests-drifted-from-harness: Freeze a test only together with its executable form and the recorded baseline that sets its threshold; route any later threshold change through the reset rule and log the old and new values.
- [High] L-20261004T150500Z-cross-library-float-fix-regressed-passing-cases: After any change to shared or general-purpose scoring code motivated by fixing one specific failing case, re-run the complete test suite before considering the fix validated -- especially when the change alters a computed numeric value rather than only a branch condition, since a value-level change can silently shift other, previously-correct cases.
- [High] L-20261004T150400Z-interface-gap-found-only-by-implementing: Before freezing a C++ (or any strongly-typed) interface header, write a throwaway sketch implementation of every declared function against the header alone, not just enough to let stub-based red verification pass -- red verification proves the header compiles, not that it is sufficient.
- [High] L-20261004T150200Z-frozen-header-default-contradicted-fixture: When a numeric constant appears in both a frozen header and a frozen fixture, grep both for that constant's name/role and diff the values before freezing either.
- [High] L-20261004T102003Z-window-semantics-off-by-one: For every parameter that defines the scored state, add a test asserting how many notes the energy function receives before writing calibration or demo code.
- [Medium] L-20261129T005500Z-gate-and-push-sent-as-parallel-calls: Never send a gate and the command it guards in the same batch of parallel tool calls. Send the gate alone, read its result, then send the guarded command; or put both in one script whose gate exits non-zero. Use parallel calls only for independent reads.
- [Medium] L-20261128T210500Z-precondition-in-and-list-ignored-by-set-e: Load `verify-before-reporting` before the first state-changing command of a task. Write every precondition as `if ! check; then exit 1; fi`, or run it as its own command and read the output before the next one; never as `check && echo ok`.
- [Medium] L-20261128T165500Z-checkpoint-status-not-verified-after-write: Run status edits as their own command, never after a `&&` chain whose earlier parts can fail. After any status change, read back every file that records status (plan/PLAN.md header, .checkpoints/state.json status and pending, RESUME.md) and check they agree before pushing.
- [Medium] L-20261122T121000Z-juce-needs-c-language: For any CMake project that will ever pull in JUCE (or other C-implementing dependencies), declare `LANGUAGES C CXX` from the start; the headless engine phase is not proof the full build is C-free.
- [Medium] L-20261122T033000Z-pitch-window-too-short-to-measure: Pitch-estimation windows must contain at least ~4 cycles of the lowest tested frequency before a measurement is called decidable; when a test cannot fail against any implementation, fix the test, not the analyser.
- [Medium] L-20261122T032000Z-raw-github-unreachable-jsdelivr-mirror: For pinned GitHub raw content, pre-approve the jsdelivr mirror URL form (rewrite host, insert `@` before the commit) and always verify content hashes from the mirror exactly as for the primary source; never weaken pins because a host is flaky.
- [Medium] L-20261119T150000Z-review-agents-assumed-available: Record agent availability as 'tool present, capacity unverified' at intake, and give every step that needs a fresh-context agent a written fallback (retry after reset, then a disclosed separated pass).
- [Medium] L-20261107T201003Z-tests-were-specified-for-owner-only-controls-that-an-agent-holding-the: Before specifying a control, ask which identity can execute and which can approve it. If the same identity does both, record the control as procedural and the consequences as an accepted risk; do not write a test that presumes two identities.
- [Medium] L-20261107T201002Z-amendment-rounds-left-stale-wording-that-contradicted-the-new-decision: After every amendment batch, search the whole plan for the phrases the batch superseded and fix or mark each hit, and add those phrases to the mechanical checker so the next batch is covered automatically.
- [Medium] L-20261106T180300Z-twelve-pairs-too-noisy-to-steer-iteration: Do not read a change in score between rounds as an effect unless the draw is held fixed or at least 30 pairs are used.
- [Medium] L-20261105T220500Z-probe-reachability-and-reprobe-before-download-steps: Probe each host the plan depends on at the start of the step that needs it, record the time, and give every download a human fallback.
- [Medium] L-20261105T221000Z-source-facts-lost-in-context-reset: Write each source into the round log's 'Sources checked' section as it is opened, with its outcome and licence, so that a context reset cannot erase it.
- [Medium] L-20261105T221500Z-aggregator-licence-label-without-creator: Treat a licence label as usable only when the page also names the creator or links the original release, and the licence is read there; otherwise list the source as a lead.
- [Medium] L-20261104T100000Z-reproduce-latent-parsers-standalone: When a check fails for reasons that do not add up, extract the exact code path into a minimal standalone reproducer first; do not assume the harness, environment or data are at fault and do not add defensive changes to unrelated code.
- [Medium] L-20261104T010000Z-spike-workload-exceeded-call-lifetime: Before launching an interpreted audio sample loop, compute total sample iterations and keep each foreground run within a measured small workload; use deterministic pairwise extreme cases and checkpoint independent stages rather than an exhaustive control-product run.
- [Medium] L-20261104T004100Z-cmake-package-needs-data-and-exec-bits: When restaging Python-provided CMake from a no-exec mount, copy the complete `cmake/data` tree, restore executable bits only in its `bin` directory, and invoke the staged binary directly rather than relying on a module entry point.
- [Medium] L-20261102T232000Z-american-conventions-and-us-sources-for-british-english-user: Write every piece of prose and every language rule for this person in British English (-ise/-yse, -our, -re, single quotation marks, day-month-year dates), and cite British academic or publisher sources (the Oxford English Dictionary, Oxford and Cambridge University Press works, university and learned-society style guides) instead of American ones, unless the person asks for another variety.
- [Medium] L-20261102T085700Z-rollout-addendum-commits-cause-predictable-tip-drift: When a controller pins audited source commits but a rollout phase publishes artifacts onto the same branches, expect uniform one-commit drift and verify parentage instead of comparing SHAs; write the observed SHA and the parent-chain evidence into the per-repository deviation record.
- [Medium] L-20261101T140000Z-intermittent-host-failure-needs-a-stress-test: For any change that touches threading or the audio path, add or run a host-style stress test (random parameter automation at several block sizes, re-prepare mid-run) in CI before merging; treat an intermittent pluginval failure as a reproducible bug to be captured by such a test, not as a flake.
- [Medium] L-20261101T130000Z-mount-build-cache-and-split-units: Never assume the primary unity file is the whole module; check for split units, headless cores, and amalgamated C units before first compile.
- [Medium] L-20261101T124000Z-sandbox-recycle-mid-build: Caches of expensive third-party checkouts live on the durable mount (`/mnt/agents/<name>-cache`), never only in `/tmp`; after any recycle, re-run the restage check before building.
- [Medium] L-20261101T042000Z-commit-gate-records-with-the-response: The commit that applies a gate response also adds/updates the gate record file on the branch that will merge; the merge checklist includes "GATE-*.md for every gate passed".
- [Medium] L-20261101T041500Z-verify-worker-bundle-before-freezing-architecture: Before freezing any browser-only architectural requirement, spike the exact bundling path and run it in a real browser; if the planning sandbox has none, mark the requirement "verify at S-000, fallback pre-decided" in the plan instead of assuming it works.
- [Medium] L-20261031T000000Z-probe-environment-class-at-run-start: Before the first build step of any run, classify the environment as stable or ephemeral with observed evidence and record it in the environment document; if ephemeral, put the restaging script and durable-surface layout in place before the first configure.
- [Medium] L-20261029T010000Z-mull-reruns-whole-suite-per-mutant: Time the unit executable before wiring up Mull; budget mutants x suite time / workers against the job limit, and choose the test subset up front.
- [Medium] L-20261028T215000Z-vst3-validator-not-in-local-suite: Run pluginval (strictness 5 or higher) in CI from the first build that produces a plugin binary; do not rely on unit tests for host-contract rules.
- [Medium] L-20261027T121000Z-wrong-knowledge-store: When the intake batch includes a knowledge store, always present the proposed location explicitly as its own numbered intake item and probe its existence (`git ls-remote` / repo API) before recording it; never silently adopt the protocol default.
- [Medium] L-20261023T223300Z-r0-table-quoted-proposals-not-adopted-text: After applying triage proposals, render the record from where each was applied (file and section), not from the proposal; label any proposal that was not adopted in full as "partly applied" with the reason, and grep the record for paths that do not exist in the plan.
- [Medium] L-20261009T234124Z-addendum-adopted-after-run-and-stores-not-read-again: Make S-000 the first plan step: clone qualitycoding/Lessons and qualitycoding/knowledge, list the lessons matching the task's tags, record the commits read in state.json, and start no research until it is done.
- [Medium] L-20261009T234120Z-readme-claims-not-tied-to-a-test-or-to-the-segmentation-condition: Before a README states a behaviour, trace each sentence to a test ID, a spike output or a stated condition, and add the condition to the sentence when there is one.
- [Medium] L-20261009T234102Z-draft-test-unsatisfiable-found-by-oracle-t-021: Before freezing any test, run it against an independent oracle implementation of the decision and fix every test the oracle cannot pass.
- [Medium] L-20261009T232008Z-addendum-adopted-after-run-stores-not-read: Add a first plan step S-000 that clones qualitycoding/Lessons and qualitycoding/knowledge, lists the lessons matching the task's tags and records the commits read, and do not start research until it is done.
- [Medium] L-20261009T193619Z-addendum-adopted-after-run-again: On the first turn of any task, before research, clone or ls-remote qualitycoding/Lessons and qualitycoding/knowledge (anonymously or with the session credentials), load the lessons whose tags match the task, and tell the human which tags and commits were used, whether or not the addendum was supplied.
- [Medium] L-20261009T192000Z-lessons-addendum-adopted-after-implementation-and-follow-on-research: On the first turn of any task, before research, run `git ls-remote https://github.com/qualitycoding/Lessons HEAD` and the same for `knowledge`; if both answer, load the lessons whose tags match the task and tell the person which tags were used, whether or not the addendum was supplied.
- [Medium] L-20261009T161100Z-audio-thread-takes-mutex-and-copies-vectors-not-in-premortem: In every pre-mortem for an audio plugin, add a lens 'what does the audio thread lock, allocate, or wait on' and mitigate by lock-free reads of a preallocated snapshot.
- [Medium] L-20261009T160900Z-juce-api-assumed-from-memory-compile-caught-and-version-floor-unchecked: Before using a JUCE API, grep the checked-out JUCE headers for it, and when a newer API is used add a minimum-version check (static_assert on JUCE_MAJOR_VERSION) to the project in the same commit.
- [Medium] L-20261009T160700Z-layout-rules-frozen-before-owner-confirmed-three-resets: Before freezing any test that encodes a domain table, show the owner the full table (every instrument and every string count in range) and the limits in one question, and record the confirmed table in state.json decisions.
- [Medium] L-20261009T160600Z-protocol-records-not-kept-one-implementation-commit: Commit once per plan step and rewrite .checkpoints/state.json in that commit; open DEVIATIONS.md at the first departure from the plan, and list in it every changed assertion, dropped test, or section-3.3 behaviour not built.
- [Medium] L-20261009T160500Z-lessons-addendum-adopted-after-implementation-again: At Phase 0, if the knowledge store is not named in intake, ask for it once, and until it is named load the default store (a repository called Lessons or knowledge owned by the target repo's owner) before research starts.
- [Medium] L-20261009T160200Z-ui-compiled-but-never-run-and-smoke-test-abandoned: When UI code cannot be run, list every UI behaviour from the plan (PLAN section 3.3) in the checkpoint's `unverified` array, each mapped to an operational test ID, and move any decision that can be computed without a window (label culling, font fit, cache key) into a pure function with a unit test.
- [Medium] L-20261009T150301Z-zoom-cost-was-measured-with-inter-raf-deltas-which-headless-: Time the work itself (performance.now around the call) for cost budgets; use frame deltas only for dropped-frame detection, and check the metric can take values other than its pacing floor.
- [Medium] L-20261009T140015Z-the-lessons-and-knowledge-addendum-was-adopted-after-plannin: Load relevant lessons at intake of every task and note which were loaded in the intake file.
- [Medium] L-20261009T123015Z-addendum-adopted-after-run-again: At intake, ask whether the lessons and knowledge repositories exist and attach them before any research, even if the addendum has not been supplied.
- [Medium] L-20261009T120019Z-protocol-adopted-mid-run-without-before-run-step: Load lessons whose domain: or tech: tags match the task before planning, even without a protocol requirement; the store README states the matching rule.
- [Medium] L-20261009T120010Z-calibration-nonlinearity-from-plan-did-not-converge: Check that a calibration target lies on the sloped part of the transfer curve (derivative well above zero) before iterating, and cap iterations with an explicit failure message.
- [Medium] L-20261009T120009Z-plate-stretch-direction-taken-from-plan: Re-derive any plan constant from the cited measurement and check its sign and direction before coding it.
- [Medium] L-20261009T120008Z-analyser-hann-window-erased-fast-decaying-modes: For decay measurements on impact sounds use an analysis window that is full at t = 0 (falling half-window) and test it on a synthetic exponentially decaying sinusoid of known T60.
- [Medium] L-20261009T120007Z-emitted-float-literals-invalid-or-subnormal: A code generator must format every number through one function that guarantees a valid literal for the target type, and tests the result by compiling it.
- [Medium] L-20261009T120004Z-published-table-orientation-misread: When a check against a published table fails by a large factor but some cells match, check the table's index orientation before suspecting the model.
- [Medium] L-20261009T120003Z-roll-correlation-metric-passed-on-legacy-engine: Run every new acceptance test against the old implementation first; a test that the old code passes is not evidence of improvement, so add the band or measure that fails it.
- [Medium] L-20261009T120002Z-partial-counter-counted-noise-floor: Define a peak counter against a local noise floor, and check it on two synthetic inputs (a known number of sinusoids, and white noise, which must give about zero) before using it on renders.
- [Medium] L-20261009T092006Z-juce-code-delivered-uncompiled-again: Before sending JUCE code, syntax-check it against the pinned JUCE headers (`git clone --depth 1 --branch <tag>` of juce-framework/JUCE, then `g++ -std=c++17 -fsyntax-only` with the module include paths), or label every file NOT COMPILED in the reply and the README.
- [Medium] L-20261009T092003Z-multi-file-patch-sent-as-snippets-partly-applied: After a multi-file change is sent as snippets, ask for the files or read the repository and grep for each new write (here `currentNumStrings.store`) before building the next feature on it; prefer returning whole files over snippets.
- [Medium] L-20261009T090805Z-generative-audio-claims-made-without-listening-or-rendering: Do not write "never repeats", "genuine" or "sounds like" about generative audio in the UI or a reply; state what was run (for example "syntax check only") and mark by-ear behaviour UNVERIFIED.
- [Medium] L-20261009T090804Z-master-compressor-without-ceiling-in-void-choir-app: A master chain that ends in a DynamicsCompressorNode must be followed by a clipper, and an offline render must show a true peak at or below -1 dBFS before the app is delivered.
- [Medium] L-20261009T090803Z-waveshaper-curve-reassigned-again-in-void-choir-app: Before delivering Web Audio code, run `grep -n "\.curve *="`: every match must sit on a WaveShaperNode created in the same function; a drive change builds a new node (quantised) and swaps it in.
- [Medium] L-20261009T090802Z-guitars-too-clean-overdrive-not-measured: Before calling a voice overdriven, render the shaper output offline at its lowest and highest note and record the harmonic levels relative to the fundamental; compare them to the reference recording (K-20261004T162310Z) rather than judging by the curve's parameters.
- [Medium] L-20261009T090801Z-tremolo-lead-arpeggiated-every-pick-sounded-like-synth: Keep the riff clock and the pick clock separate: pitch may change only on riff steps, and every pick's envelope must stay at or above half its peak until 90% of the pick interval.
- [Medium] L-20261008T173535Z-cymbals-checked-against-own-recipe-not-realism: For every cymbal or hat voice, compute the energy above 2 kHz and the frequency below which 95% of the energy lies, print them beside a reference recording or K-20261004T162314Z, and do not call a voice metallic from partial positions alone.
- [Medium] L-20261007T150832Z-analysis-windows-overlapped-dropout-and-contaminated-profile: Subtract excluded intervals from every analysis window explicitly and assert that no window intersects any excluded interval at either edge; when an overlap is found, measure its effect on the results rather than reason about it.
- [Medium] L-20261007T150800Z-host-facing-accessors-missing: Before freezing interfaces, list every value the plugin layer must read from the core (latency, UI state snapshot, tuning, parameter ranges) and give each an accessor in the stub header.
- [Medium] L-20261007T150100Z-no-credentials-in-command-lines: Never expand a credential into a command line, URL, header argument or file; use the tool's own authenticated client.
- [Medium] L-20261007T150000Z-sandbox-no-pip-no-sudo: In a sandbox without sudo, create Python venvs with `--without-pip` plus get-pip.py and take build tools from release binaries; never assume apt or system pip.
- [Medium] L-20261004T162220Z-beat-phase-biased-harmonic-levels: When measuring harmonic levels of a source with detuned oscillators, average over an integer number of beat periods with a rectangular window, or disable the detuned layer, before comparing pitches.
- [Medium] L-20261004T162216Z-dynamics-compressor-assumed-ideal: Do not use a DynamicsCompressorNode as a peak ceiling or place one on a subset of parallel paths; follow it with a clipper for a ceiling, and measure path latency with an impulse whenever a compressor is added.
- [Medium] L-20261004T162215Z-waveshaper-curve-reassigned: Never assign WaveShaperNode.curve twice; to change a curve, build a new WaveShaperNode and swap it into the graph.
- [Medium] L-20261004T162210Z-user-premise-dismissed-instead-of-asked: When a user's description of their system conflicts with the code, state what the code does and ask which meaning they intend before calling the premise wrong or designing tests around either reading.
- [Medium] L-20261004T161503Z-audacity-commands-coded-from-memory: Strengthens L-20261004T102001Z: before shipping code that calls an external command set or API you cannot execute, fetch its official reference in the same turn, record each command used as a K- item with its locator, and mark any command you could not confirm as UNVERIFIED in a code comment and in the reply.
- [Medium] L-20261004T161500Z-fade-in-onset-clipped-by-single-threshold: For any threshold-based onset or offset detector, use two thresholds (a confirmation level and a lower extension level) and test it on a synthetic input with a slow fade before accepting it.
- [Medium] L-20261004T102010Z-plan-controls-not-traced-to-delivery: Before closing implementation, map every plan step and pre-mortem control to a file or test that delivers it, and list each unmapped one in DEVIATIONS.md.
- [Medium] L-20261004T102007Z-sandbox-reset-lost-working-tree: At the start of each turn that continues a run, verify the working tree with git -C <dir> rev-parse HEAD, restore from the remote if it fails, and refresh the exported bundle after every push.
- [Low] L-20261204T223000Z-text-edit-broke-a-frozen-substring-check: Before editing any user-facing text, grep `tests/` for the phrase and change it only by appending or prepending outside the matched substring.
- [Low] L-20261204T220100Z-branch-name-taken-from-habit: Read the step's Actions in plan/PLAN.md before running the first git command of that step.
- [Low] L-20261204T220200Z-step-helper-recorded-a-sub-step-as-complete: Call the checkpoint helper only with a step id that exists in plan/PLAN.md, and only after the step's Done-when has been checked.
- [Low] L-20261203T101900Z-popen-breaks-the-windows-build: Do not use POSIX-only calls in code that CMake builds on every platform; build or compile-check new targets for the other platforms' APIs before pushing.
- [Low] L-20261128T150200Z-records-not-updated-when-design-changed: After each hardening round, grep the assumption and decision tables for every identifier the round changed and re-read those rows, including the rejected-alternative column.
- [Low] L-20261107T201005Z-output-restrictions-were-set-on-a-privacy-assumption-before-asking-wha: Ask the owner early which data is already public, and verify what can be verified (repository visibility through the API), before choosing what outputs must hide.
- [Low] L-20261106T180500Z-owner-extension-needs-a-recorded-route: When freezing a cap on rounds, freeze the extension route with it and require each use to be recorded.
- [Low] L-20261106T180400Z-scan-for-leaks-must-skip-audio-payload: Scan metadata and file names; never raw sample bytes.
- [Low] L-20261106T063000Z-zstd-cli-shim: Before relying on any compression/archival CLI in a build, check `which <tool>` and, if absent but the library exists, build a tiny shim on executable storage.
- [Low] L-20261104T004000Z-configured-package-index-unreachable: When a package-index DNS or connection failure occurs, identify the configured index and switch explicitly to the verified public PyPI index without changing package pins; do not treat the failure as evidence that a package version is unavailable.
- [Low] L-20261101T042300Z-probe-knowledge-store-dont-adopt-defaults: At intake, verify the knowledge store is reachable and record its location + commit + readability in .checkpoints/state.json; if it postdates the work or is unreadable, record that in research/PRIOR_KNOWLEDGE.md — never assume the default silently.
- [Low] L-20261009T161500Z-work-and-build-directories-vanished-between-turns: Commit a script (tools/bootstrap_test_env.sh) that clones the pinned JUCE tag and configures the test targets, and run it as the first command of every turn that needs a build.
- [Low] L-20261009T161300Z-stale-compile-unverified-statements-and-frozen-headers-on-retired-tests: When a status changes, edit every row that states it; when a test is retired, replace its FROZEN header with 'RETIRED - not built' in the same commit and note it in FROZEN.md.
- [Low] L-20261009T160300Z-single-core-sandbox-builds-exceeded-tool-limit-background-jobs-died: For any build that may exceed 250 s, start it with `setsid nohup <cmd> > log 2>&1 < /dev/null &` and poll the log, or build one target per call with `timeout 280`; never start a long build without one of these two.
- [Low] L-20261009T152201Z-the-checkpoint-state-was-never-updated-after-planning-and-th: Update state.json at the end of every implementation step and append to an execution log with step, commit, time and run id.
- [Low] L-20261009T140014Z-the-addendum-s-gate-id-g-003-collided-with-the-plan-s-own-g-: Namespace gate IDs by source (for example PUSH-1) or allocate the next free number.
- [Low] L-20261009T120006Z-plate-table-too-short-for-mode-budget: Choose the search bound from the required count (Weyl estimate N ~ lambda^2/4) with margin, and assert the row count after generation.
- [Low] L-20261009T092005Z-assumed-visual-studio-2022-log-said-18: Read the compiler path and version from the person's log before naming a Visual Studio version or generator, and ask for the output of `cmake --help` (generator list) when a generator name is needed.
- [Low] L-20261007T151000Z-large-evidence-off-impl-branch: Plan audio gate evidence on a dedicated orphan branch (`evidence/<gate>`), git-ignore renders on the implementation branch, and keep only SHA256SUMS on it.
- [Low] L-20261007T150200Z-restart-means-fresh-state: When told to restart, use only the remote repository and the current conversation as inputs; do not open other sessions' scratchpads.
- [Low] L-20261004T162221Z-fit-range-chosen-before-reference-bandwidth: Measure the reference's spectral centroid and band-energy distribution before choosing a fitting range, and fit at least up to the frequency below which about 95% of its energy lies.
- [Low] L-20261004T151000Z-parameter-range-set-without-attainable-range-check: Before setting a user-facing range for any target fed to a directed/weighted sampler, check the knowledge store (or run a quick attainable-range measurement) for the specific configuration being used, not the model's nominal or published range; this is now the second occurrence of this exact mistake in this codebase's history -- treat 'range = model's published range' as a default to actively distrust, not a safe shortcut.

## How each loaded lesson is applied

| Lesson | Applied as |
|---|---|
| L-20261106T010000Z-verify-blind-references-against-sources | T-070 (Critical): reference clips correlated >= 0.99 with sources, plus (after PM-02) the reference-side clip must fit the reference stem 20 dB better than the candidate stem, checked failing with an inverted key on a -80 dB bundle (SP04b); SHEET.md checked for side information |
| L-20261004T150300Z-fixture-cents-reference-undeclared | tests/fixtures/refs/README.md declares F, resampling, cap and TEMP for every reference (D-011) |
| L-20261128T175500Z-page-wiring-untested-below-pure-helpers | T-060 to T-062 |
| L-20261107T213401Z-provider-swap-done-by-annotation-without-re-deriving-the-operating-model | Applied to the engine change after R5: D-003 re-derived, not annotated |
| L-20261106T180200Z-reference-fit-before-listening | S-LISTEN step 3 measures candidates against references before round 1 |
| L-20261106T180100Z-frozen-metric-caps-the-property-under-listening | METRICS.md (S-LISTEN step 3) names the property: candidate-reference agreement in dB |
| L-20261104T013500Z-plan-evidence-branch-contract-mismatch | Cold read (3.6) checks paths; T-070 names the files make_blind_pairs.py actually writes (checked in SP04) |
| L-20261101T041800Z-perf-harness-must-exercise-what-it-reports | T-030/T-031 assert the block count, and --pot-sweep exercises the controls whose cost is measured |
| L-20261015T090000Z-public-repo-artifacts-are-publication | G-002 note: CI uploads only JUnit and logs; repository visibility checked (public) |
| L-20261009T234100Z-intake-defaults-and-draft-numbers-stated-before-measurement | A-016 labelled unmeasured default; T-030/T-031 docstring |
| L-20261009T120011Z-numeric-realism-targets-set-before-attainable-range | T-022/T-030/T-031 thresholds labelled unmeasured defaults with G-005; T-010 derived from SP02 |
| L-20261008T151500Z-reasoned-expected-value-wrong | Expected values come from executed scripts: make_values.py, make_refs.py (T-001, T-010) |
| L-20261007T150700Z-regime-selection-per-note | N/A: no exciter |
| L-20261007T150600Z-control-mapping-formulas-unverified | D-004: host value is the wiper position; taper stays inside the circuit; T-022 parity under automation exercises the mapping |
| L-20261007T150500Z-linear-bore-realism-ceiling | N/A: no instrument model |
| L-20261007T150400Z-threshold-not-checked-against-reference-spread | T-010/T-011 threshold computed on the reference data in SP02 and by the oracle run (sp04 oracle_green.out) |
| L-20261004T162217Z-nonstationary-recording-analysed-as-one-note | N/A: no recordings analysed |
| L-20261004T162213Z-timbre-invariance-measured-on-whole-chain | N/A: no pitch-invariance metric |
| L-20261004T162211Z-frozen-tests-drifted-from-harness | Every threshold is derived beside its test (T-010 from SP02; T-022/T-030 marked unmeasured default with G-005) |
| L-20261004T150500Z-cross-library-float-fix-regressed-passing-cases | HANDOFF.md: every step re-runs the whole frozen suite in CI before its Done-when |
| L-20261004T150400Z-interface-gap-found-only-by-implementing | Applied in spirit: tests/oracle/pd_oracle.py implements value parse and render against the interface before freezing; C# interfaces are black-box CLI (D-009) |
| L-20261004T150200Z-frozen-header-default-contradicted-fixture | D-008/D-009: constants appear only in fixtures generated by scripts (make_refs.py, make_values.py); no frozen header |
| L-20261004T102003Z-window-semantics-off-by-one | N/A: no scored note windows in this project |
| L-20261129T005500Z-gate-and-push-sent-as-parallel-calls | HANDOFF.md: a gate and the command it guards are never sent in parallel |
| L-20261128T210500Z-precondition-in-and-list-ignored-by-set-e | HANDOFF.md: preconditions as if ! check; then exit 1; fi |
| L-20261128T165500Z-checkpoint-status-not-verified-after-write | Phase 5 reads back PLAN header and state.json from the remote |
| L-20261122T121000Z-juce-needs-c-language | N/A: no JUCE |
| L-20261122T033000Z-pitch-window-too-short-to-measure | N/A |
| L-20261122T032000Z-raw-github-unreachable-jsdelivr-mirror | N/A: no raw GitHub downloads in the plan |
| L-20261119T150000Z-review-agents-assumed-available | PROFILE.md tier map records capacity unverified; S-REVIEW fallback |
| L-20261107T201003Z-tests-were-specified-for-owner-only-controls-that-an-agent-holding-the | N/A: no two-identity controls |
| L-20261107T201002Z-amendment-rounds-left-stale-wording-that-contradicted-the-new-decision | Cold read greps superseded phrases (netlist subcommand, 21.02) after amendments |
| L-20261106T180300Z-twelve-pairs-too-noisy-to-steer-iteration | S-LISTEN step 9 and G-LISTEN: iteration steered by demo answers, not by score changes |
| L-20261105T220500Z-probe-reachability-and-reprobe-before-download-steps | S-000 action 3 |
| L-20261105T221000Z-source-facts-lost-in-context-reset | Round logs written as sources were opened |
| L-20261105T221500Z-aggregator-licence-label-without-creator | Register licences read from LICENSE files (R7 review) |
| L-20261104T100000Z-reproduce-latent-parsers-standalone | S-003 failure rule |
| L-20261104T010000Z-spike-workload-exceeded-call-lifetime | Spikes kept short (SP02 0.25 s, 11 s run) |
| L-20261104T004100Z-cmake-package-needs-data-and-exec-bits | N/A: cmake from the runner image |
| L-20261102T232000Z-american-conventions-and-us-sources-for-british-english-user | All plan prose in British English; S-013 |
| L-20261102T085700Z-rollout-addendum-commits-cause-predictable-tip-drift | N/A: no rollout controller |
| L-20261101T140000Z-intermittent-host-failure-needs-a-stress-test | S-ADVERSARIAL action 1 (automation at every block size); pluginval strictness 5 |
| L-20261101T130000Z-mount-build-cache-and-split-units | N/A: no JUCE unity build |
| L-20261101T124000Z-sandbox-recycle-mid-build | N/A: environment stable; builds in CI |
| L-20261101T042000Z-commit-gate-records-with-the-response | HANDOFF.md gate record rules; S-INTEGRATE |
| L-20261101T041500Z-verify-worker-bundle-before-freezing-architecture | Applied to the iPlug2 shell: S-004 spike with pre-decided fallback (D-004, G-004) |
| L-20261031T000000Z-probe-environment-class-at-run-start | 0.1 diagnostic recorded the class (stable) with evidence |
| L-20261029T010000Z-mull-reruns-whole-suite-per-mutant | N/A: S-MUTATE omitted (D-013) |
| L-20261028T215000Z-vst3-validator-not-in-local-suite | S-004 runs pluginval from the first plug-in build; T-024 |
| L-20261027T121000Z-wrong-knowledge-store | A-015 probed and listed as its own intake item |
| L-20261023T223300Z-r0-table-quoted-proposals-not-adopted-text | This table cites where each rule is applied in the plan files |
| L-20261009T234124Z-addendum-adopted-after-run-and-stores-not-read-again | R0 ran before research (this file) |
| L-20261009T234120Z-readme-claims-not-tied-to-a-test-or-to-the-segmentation-condition | S-013 action 1 |
| L-20261009T234102Z-draft-test-unsatisfiable-found-by-oracle-t-021 | tests/oracle/pd_oracle.py run green on T-001..T-003, T-010, T-011 (research/spikes/sp04-bundle-check/oracle_green.out) |
| L-20261009T232008Z-addendum-adopted-after-run-stores-not-read | R0 ran before research (this file) |
| L-20261009T193619Z-addendum-adopted-after-run-again | R0 ran before research (this file) |
| L-20261009T192000Z-lessons-addendum-adopted-after-implementation-and-follow-on-research | R0 ran before research (this file) |
| L-20261009T161100Z-audio-thread-takes-mutex-and-copies-vectors-not-in-premortem | S-010 action 1 (no allocation, no lock on the audio thread); pre-mortem lens |
| L-20261009T160900Z-juce-api-assumed-from-memory-compile-caught-and-version-floor-unchecked | N/A to JUCE; generalised: iPlug2 used at a pinned commit and built in S-004 before S-010 |
| L-20261009T160700Z-layout-rules-frozen-before-owner-confirmed-three-resets | N/A: no domain table frozen; all intake values shown to the owner in the intake batch |
| L-20261009T160600Z-protocol-records-not-kept-one-implementation-commit | HANDOFF.md: one commit per step; DEVIATIONS.md opened in S-000 |
| L-20261009T160500Z-lessons-addendum-adopted-after-implementation-again | R0 ran before research (this file) |
| L-20261009T160200Z-ui-compiled-but-never-run-and-smoke-test-abandoned | T-060 to T-062 run the editor in Chromium (S-012) |
| L-20261009T150301Z-zoom-cost-was-measured-with-inter-raf-deltas-which-headless- | S-011: bench times the work itself (Stopwatch around each block) |
| L-20261009T140015Z-the-lessons-and-knowledge-addendum-was-adopted-after-plannin | R0 ran before research (this file) |
| L-20261009T123015Z-addendum-adopted-after-run-again | R0 ran before research (this file) |
| L-20261009T120019Z-protocol-adopted-mid-run-without-before-run-step | R0 ran before research (this file) |
| L-20261009T120010Z-calibration-nonlinearity-from-plan-did-not-converge | N/A: no calibration loop |
| L-20261009T120009Z-plate-stretch-direction-taken-from-plan | N/A |
| L-20261009T120008Z-analyser-hann-window-erased-fast-decaying-modes | N/A |
| L-20261009T120007Z-emitted-float-literals-invalid-or-subnormal | S-009 action 2 (one literal-formatting function); T-021 |
| L-20261009T120004Z-published-table-orientation-misread | N/A: no published tables used |
| L-20261009T120003Z-roll-correlation-metric-passed-on-legacy-engine | Red verification against the stub; oracle runs show T-010 passes for a correct engine and the stub fails |
| L-20261009T120002Z-partial-counter-counted-noise-floor | N/A: no peak counter |
| L-20261009T092006Z-juce-code-delivered-uncompiled-again | N/A to JUCE; generalised: T-021 compiles every generated engine with warnings as errors |
| L-20261009T092003Z-multi-file-patch-sent-as-snippets-partly-applied | HANDOFF.md: implementer commits whole files to the branch; no snippets |
| L-20261009T090805Z-generative-audio-claims-made-without-listening-or-rendering | S-013: README states only tested behaviour; G-LISTEN before any "sounds like" claim |
| L-20261009T090804Z-master-compressor-without-ceiling-in-void-choir-app | N/A: no master chain |
| L-20261009T090803Z-waveshaper-curve-reassigned-again-in-void-choir-app | N/A: no Web Audio code |
| L-20261009T090802Z-guitars-too-clean-overdrive-not-measured | G-LISTEN question 2 asks whether the TS-9 sounds like an overdrive; METRICS.md measures candidates against references |
| L-20261009T090801Z-tremolo-lead-arpeggiated-every-pick-sounded-like-synth | N/A: no generative audio |
| L-20261008T173535Z-cymbals-checked-against-own-recipe-not-realism | N/A: no percussion |
| L-20261007T150832Z-analysis-windows-overlapped-dropout-and-contaminated-profile | N/A: no windowed analysis of recordings |
| L-20261007T150800Z-host-facing-accessors-missing | S-009 action 4 and D-008 manifest list every host-facing value (parameters, defaults, kNumParams) |
| L-20261007T150100Z-no-credentials-in-command-lines | HANDOFF.md Rule 16 restated; no token used anywhere in the plan |
| L-20261007T150000Z-sandbox-no-pip-no-sudo | ENVIRONMENT.md uses a venv in S-000; planning sandbox had root apt (recorded) |
| L-20261004T162220Z-beat-phase-biased-harmonic-levels | N/A: no harmonic-level metric |
| L-20261004T162216Z-dynamics-compressor-assumed-ideal | N/A: no Web Audio code |
| L-20261004T162215Z-waveshaper-curve-reassigned | N/A: no Web Audio code |
| L-20261004T162210Z-user-premise-dismissed-instead-of-asked | N/A: owner premises taken as intake defaults; the one contradiction (iPlug2 licence) recorded as C-010 without dismissing the design |
| L-20261004T161503Z-audacity-commands-coded-from-memory | Applied generally: pluginval strings read from source (C-030); no external command set coded from memory |
| L-20261004T161500Z-fade-in-onset-clipped-by-single-threshold | N/A: no onset detector built; make_blind_pairs cuts by --window start |
| L-20261004T102010Z-plan-controls-not-traced-to-delivery | S-RETRO input; TRACEABILITY.md maps every control to a test or step |
| L-20261004T102007Z-sandbox-reset-lost-working-tree | S-000 (checks the branch on the remote), Rule 6 push cadence in HANDOFF.md |
| L-20261204T223000Z-text-edit-broke-a-frozen-substring-check | HANDOFF.md: grep tests/ before editing user-facing text |
| L-20261204T220100Z-branch-name-taken-from-habit | PLAN.md writes branch names out in full |
| L-20261204T220200Z-step-helper-recorded-a-sub-step-as-complete | HANDOFF.md: checkpoint only after Done-when is checked |
| L-20261203T101900Z-popen-breaks-the-windows-build | CI matrix builds every target on Windows (D-012) |
| L-20261128T150200Z-records-not-updated-when-design-changed | Round 2 grep of DECISIONS for superseded identifiers |
| L-20261107T201005Z-output-restrictions-were-set-on-a-privacy-assumption-before-asking-wha | Repository visibility checked through the API (public) before deciding evidence routes |
| L-20261106T180500Z-owner-extension-needs-a-recorded-route | G-LISTEN and G-005 round limits with override responses |
| L-20261106T180400Z-scan-for-leaks-must-skip-audio-payload | N/A: no private references to scan for |
| L-20261106T063000Z-zstd-cli-shim | N/A |
| L-20261104T004000Z-configured-package-index-unreachable | Decision rule for restore failures (D-009) |
| L-20261101T042300Z-probe-knowledge-store-dont-adopt-defaults | state.json lesson_store/knowledge_store with commits |
| L-20261009T161500Z-work-and-build-directories-vanished-between-turns | S-004 fetch_iplug2.sh re-creates the cache; CI cache |
| L-20261009T161300Z-stale-compile-unverified-statements-and-frozen-headers-on-retired-tests | HANDOFF.md: retired tests need an amendment, never a silent edit |
| L-20261009T160300Z-single-core-sandbox-builds-exceeded-tool-limit-background-jobs-died | Builds run in CI (D-009); none in the planning sandbox |
| L-20261009T152201Z-the-checkpoint-state-was-never-updated-after-planning-and-th | HANDOFF.md: EXECUTION_LOG.md row per step attempt; state.json updated at every checkpoint |
| L-20261009T140014Z-the-addendum-s-gate-id-g-003-collided-with-the-plan-s-own-g- | GATES.md uses G-002..G-005 and G-LISTEN; G-003 is the store gate only |
| L-20261009T120006Z-plate-table-too-short-for-mode-budget | N/A |
| L-20261009T092005Z-assumed-visual-studio-2022-log-said-18 | S-009 msvc_env.sh finds VS with vswhere; runner pinned to windows-2022 (D-012) |
| L-20261007T151000Z-large-evidence-off-impl-branch | S-LISTEN step 7: evidence on orphan branch evidence/G-LISTEN |
| L-20261007T150200Z-restart-means-fresh-state | N/A in this run (no restart requested); HANDOFF.md resume rules |
| L-20261004T162221Z-fit-range-chosen-before-reference-bandwidth | N/A: no fitting |
| L-20261004T151000Z-parameter-range-set-without-attainable-range-check | N/A: no user-facing target ranges for a sampler |

## Skipped lessons

- L-20261204T210100Z-plan-checks-that-cannot-fail promoted:ci-gate-must-be-able-to-fail
- L-20261122T120000Z-passive-coupled-strings-run-away promoted:audio-dsp-verification
- L-20261204T213000Z-evidence-cited-but-not-committed promoted:claims-need-evidence
- L-20261204T210200Z-decisions-did-not-state-what-the-frozen-tests-assert promoted:frozen-test-integrity
- L-20261204T210000Z-verbatim-rule-extraction-matched-the-wrong-numbered-list promoted:plan-record-integrity
- L-20261203T101300Z-coarse-onset-metrics-hid-the-heard-cue promoted:audio-dsp-verification
- L-20261203T101100Z-blind-pair-clip-cut-at-midi-time-not-onset promoted:audio-dsp-verification
- L-20261203T101000Z-blind-pair-reference-sample-rate-mislabelled promoted:audio-dsp-verification
- L-20261130T172523Z-done-when-tests-need-later-steps-stubs promoted:frozen-test-integrity
- L-20261130T165503Z-intake-performance-targets-without-a-gate promoted:ci-gate-must-be-able-to-fail
- L-20261129T221502Z-resume-guard-ignored-the-model promoted:tests-must-detect-realistic-defects
- L-20261128T014500Z-planted-secret-in-negative-control promoted:ci-gate-must-be-able-to-fail
- L-20261122T031000Z-block-end-capture-staircase promoted:audio-dsp-verification
- L-20261122T030000Z-waveguide-loop-gain-per-pass promoted:audio-dsp-verification
- L-20261120T150000Z-bilinear-prewarp-unguarded-near-nyquist promoted:audio-dsp-verification
- L-20261120T120000Z-v1-test-encoded-an-impossible-direction promoted:audio-dsp-verification
- L-20261120T090000Z-oracle-premise-not-run-on-the-tests-actual-input promoted:audio-dsp-verification
- L-20261119T130000Z-test-validity-asserted-before-prediction promoted:frozen-test-integrity
- L-20261107T213402Z-quota-and-cadence-arithmetic-was-not-done-before-choosing-a-weekly-job promoted:plan-external-dependency-probe
- L-20261106T120000Z-red-runner-green-path promoted:frozen-test-integrity
- L-20261105T215000Z-fixed-loudness-target-impossible-for-percussion promoted:audio-dsp-verification
- L-20261104T014600Z-spike-caught-filter-and-bandwidth-defects promoted:audio-dsp-verification
- L-20261102T085622Z-git-transport-blocked-use-git-database-api promoted:git-push-access-and-credentials
- L-20261028T220000Z-decibelstogain-minusinfinity-misuse promoted:juce-plugin-glue-checks
- L-20261022T120000Z-store-not-found-ask-human promoted:git-push-access-and-credentials
- L-20261009T160100Z-frozen-test-edited-and-hash-manifest-regenerated-by-implementer promoted:frozen-test-integrity
- L-20261009T123005Z-corroborated-label-without-independent-sources promoted:claims-need-evidence
- L-20261009T120015Z-research-note-stated-recalled-details-as-cited-facts promoted:claims-need-evidence
- L-20261009T120012Z-residual-noise-level-41-db-low-found-only-by-spectrogram promoted:audio-dsp-verification
- L-20261009T120001Z-wav-writer-clipped-baseline-before-analysis promoted:audio-dsp-verification
- L-20261009T092002Z-note-routing-changed-twice-never-tabulated-key-to-hz promoted:juce-plugin-glue-checks
- L-20261009T092001Z-ui-code-edited-and-bug-diagnosed-without-reading-displayed-component promoted:juce-plugin-glue-checks
- L-20261008T173536Z-juce-glue-delivered-uncompiled promoted:juce-plugin-glue-checks
- L-20261008T173532Z-untested-claims-stated-as-fact-four-times promoted:claims-need-evidence
- L-20261008T173530Z-gain-staging-masked-by-normalising-renderers promoted:audio-dsp-verification
- L-20261008T010500Z-circular-fft-filter-fakes-onsets promoted:audio-dsp-verification
- L-20261007T150300Z-hand-typed-frozen-constant promoted:frozen-test-integrity
- L-20261004T150100Z-stray-superseded-test-files promoted:frozen-test-integrity
- L-20261204T235900Z-anchor-text-duplicated-by-insert-edit promoted:plan-record-integrity
- L-20261204T234400Z-review-evidence-kept-in-scratch-outside-the-repository promoted:claims-need-evidence
- L-20261204T234100Z-run-records-written-with-placeholders-and-back-dated-times promoted:plan-record-integrity
- L-20261204T233600Z-review-caught-defects-not-recorded-as-lessons promoted:plan-record-integrity
- L-20261204T210900Z-planning-lessons-recorded-late promoted:plan-record-integrity
- L-20261203T101400Z-level-estimate-ignored-a-downstream-stage promoted:audio-dsp-verification
- L-20261203T101200Z-reference-sets-differ-in-recording-configuration promoted:audio-dsp-verification
- L-20261130T203002Z-accepted-untested-path-was-the-first-use-flow promoted:frozen-test-integrity
- L-20261130T165504Z-stale-resume-note-after-many-commits promoted:plan-record-integrity
- L-20261119T160200Z-absence-of-evidence-without-targeted-search promoted:claims-need-evidence
- L-20261119T130100Z-test-written-against-guessed-processor-api promoted:juce-plugin-glue-checks
- L-20261113T210500Z-comb-check-measured-standing-wave-ratio promoted:audio-dsp-verification
- L-20261104T014500Z-credentials-in-command-lines promoted:git-push-access-and-credentials
- L-20261009T092004Z-claims-attributed-to-sources-not-read promoted:claims-need-evidence
- L-20261008T173531Z-editor-note-labels-diverged-from-midi-map promoted:juce-plugin-glue-checks
- L-20261004T162219Z-pitch-tracker-octave-errors promoted:audio-dsp-verification
- L-20261004T162218Z-unmeasured-claims-stated-as-fact promoted:claims-need-evidence
- L-20261004T162214Z-dsp-test-measured-wrong-quantity promoted:audio-dsp-verification
- L-20261004T162212Z-unsatisfiable-frozen-assertions promoted:frozen-test-integrity
- L-20261004T102001Z-recalled-literature-facts-wrong promoted:claims-need-evidence
- L-20261204T234300Z-run-id-placeholder-doubled-the-gen-prefix promoted:plan-record-integrity
- L-20261204T234200Z-amendment-inserted-a-decision-twice superseded
- L-20261204T220300Z-new-test-written-with-an-unchecked-helper promoted:frozen-test-integrity
- L-20261130T203014Z-source-register-counts-typed-not-computed promoted:claims-need-evidence
- L-20261004T162228Z-analysis-window-padding-overlapped-exclusion superseded

## Knowledge items reused

- K-20261112T134530Z (environment classes), K-20261112T134540Z (tier map), K-20261119T150100Z (subagent rate limits), K-20261009T193501Z / K-20261105T223300Z (egress; superseded in practice by this run's probe, C-021), K-20261104T005100Z (VST3 SDK MIT, C-011), K-20261007T160010Z..K-20261104T005300Z (pluginval, C-027), K-20261007T160017Z..K-20261204T171600Z (action pins, re-checked as C-024), K-20261007T160024Z (windows-2025 has VS 2026), K-20261009T092107Z (MSVC needs vcvars, S-009), K-20261027T123100Z (JUCE 8 licensing: supports not using JUCE).
