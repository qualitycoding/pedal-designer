# Adversarial review (S-ADVERSARIAL)

Method: a separated pass by the implementer (the same tier substitution as reviews/CODE_REVIEW.md; this session starts no other agent), reading the code that takes input from outside and asking, for each input, "what is the worst value or size?". Each attempt below says what was tried, whether it broke, and the evidence. "Reproduced" means a test failed against the code before the fix; "found by reading" means the code path was read and a fix and test were added, but no run against the unfixed code was made (C# builds and tests run only in CI here, so the unfixed C# was not run).

## Confirmed breaks

| ID | Severity | Input | What happened | Evidence | Fix | Test | Status |
|----|----------|-------|---------------|----------|-----|------|--------|
| A-001 | High | A NaN host value for a parameter (`setHostValue(id, NaN)`, or a restored state or reset holding NaN) | `clamp01` let NaN through. The engine took a NaN control, recovered at every block (12 recoveries in the local run) and stayed silent; for a switch, `static_cast<int>(floor(NaN))` indexed the position table out of range. Infinite and huge values were clamped correctly. | Reproduced: `tests_extra/cpp/pd_dsp_tests.cpp` mode `hostile` failed against the old `pd_plugin_dsp.hpp` ("host value nan for parameter 0 does not give the sound of no change") and passes after the fix. | NaN is dropped in `setHostValue` and replaced by the default at `reset`; `clamp01` maps NaN to 0 as a last line. | `test_nan_infinite_and_huge_host_values_do_not_reach_the_engine[ts9]` and `[sp3t]`: every parameter, seven bad values, eleven block sizes, compared sample for sample with a reference given the clamped value. | Fixed (this commit). |
| A-002 | Medium | A schematic whose pot has `Wipe="NaN"`, `"Infinity"`, `"7"` or `"-0.5"` | Found by reading: `Wipe` is a plain double, outside the Quantity checks of pre-flight; export wrote it as the plug-in's default control value, so the plug-in started with an engine control outside 0..1 or NaN. | Found by reading; the five refusal tests pass in CI at ad7faff on both runners. | `SchematicGuard.CheckPotPositions` (before anything is solved) in `Exporter.Emit`; a second check on the controls list; pre-flight reports INVALID_VALUE for an `IPotControl` outside 0..1. | `test_pot_position_that_is_not_from_0_to_1_is_refused_by_export` (5 parameters). | Fixed. |
| A-003 | Low | `1e-400 F`, `1e-400 ohm`, or a fraction with 400 leading zeros | Found by reading: the number parsed to zero, so a typed non-zero value became a zero resistor or capacitor with no message. | Found by reading; tests pass in CI at ad7faff. | `Values.Underflowed`: a non-zero digit with a zero result is refused ("too small"); a real zero (`0`, `0.0`, `0e-9`, `0R`) is still accepted. | `test_value_that_underflows_to_zero_is_refused` (3), `test_a_real_zero_is_still_a_value` (4). | Fixed. |
| A-004 | Medium (unconfirmed as a crash) | An XML file nested 20,000 elements deep | Found by reading: `SchematicGuard` limited only embedded-circuit depth, so generic element nesting reached the recursive readers downstream, where a stack overflow cannot be caught. Whether LiveSPICE's reader really recurses per level was not established. | The test passes in CI at ad7faff (exit 4 with a JSON error from preflight, controls and export emit); the unfixed code was not run. | `SchematicGuard.MaxElementDepth = 1000`. | `test_deeply_nested_elements_are_refused_not_a_stack_overflow`. | Fixed as hardening. |
| A-005 | Low | `FileService.Read` and `file.parse` on hostile files (DTD, deep text) | See CR-002 and CR-003 in reviews/CODE_REVIEW.md. | | Guarded in 13e966d. | `test_file_parse_reads_a_schematic_from_its_text` covers the good path; a DTD refusal test over the server was not added (see gaps). | Fixed in S-REVIEW. |

Lesson L-20261216T231500Z records the omission behind A-001 to A-004; knowledge item K-20261216T231600Z records the NaN clamp fact.

## Attempts that held

- Hostile and malformed `.schx` through `preflight`, `controls` and `export emit`: invalid UTF-8, UTF-16 without a BOM, an empty file, 16 KiB of binary bytes, a folder named `*.schx`, a missing file: all exit 4 with a JSON error (`tests_extra/test_adversarial.py`, passing in CI at ad7faff on both runners). External entities and a DTD: T-043 (frozen). Unknown types: T-042 and T-043.
- Export names: the rule `^[A-Za-z][A-Za-z0-9 _-]{0,47}\z` leaves no dot, no Unicode letter and no path separator, so trailing dots, NTFS stream names (`a:b`) and `..` cannot occur; Windows device names in any case, with trailing spaces, are refused (`NameRules`). Read, not re-tested beyond the frozen name tests.
- Value strings: Unicode lookalikes (Cyrillic letters, full-width digits) fail the ASCII-only regular expressions and `char.IsAsciiDigit`; exponent overflow gives infinity, which is refused; both read, covered by T-0xx value cases for the common forms.
- A second build of one folder while the first runs: an operating-system lock (`BuildLock`), released when its holder dies; existing test for the killed fetch.
- Pot automation at every block size: every parameter moved at every block for blocks of 1, 2, 7, 63, 64, 65, 255, 256, 257, 1000 and 4097 samples gives finite output and no recovery (`hostile` mode).
- A missing toolchain: dialog and command line list what is missing (`test_export_dialog_lists_the_missing_tools_in_plain_words`, T-025).
- A failing cmake step: now shown as a message (CR-001); no test makes cmake fail on purpose (gap).

## Not attempted or not established (gaps)

- A circuit whose emitted code is enormous: the OVER_BUDGET pre-flight check and the frozen budget tests cover the cost per sample, not the size of `Engine.cpp`; not probed.
- Long paths on Windows (an export folder deeper than MAX_PATH): not probed; a failure would appear as a cmake or compiler error, now readable (CR-001).
- A path containing `;` in `--iplug2` or the output folder: the template `include(${IPLUG2_DIR}/iPlug2.cmake)` is unquoted; not tested, so not claimed as a break.
- No timeout and no output cap on child processes (R-REV-05).
- A server-level DTD refusal test for `file.parse` and `file.read` (the guard is the shared `SchematicGuard`, which T-043 covers through the command line).

## Blocking S-INTEGRATE?

No Critical or High break is open: A-001 (High) is fixed and tested. The limits above are listed in the pull request description.
