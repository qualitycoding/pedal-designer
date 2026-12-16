# TEST_CHALLENGE TC-001: four frozen pre-flight fixtures are not well-formed XML

- Raised by: the implementer, during S-007, 2026-12-16
- Items: T-013, T-014, T-015 (`tests/test_preflight.py::test_T013_to_T017_errors`, parameters `pf_no_ground`, `pf_no_input`, `pf_no_output`), T-019 (`test_T019_bjt_cutoff_warning`, fixture `pf_bjt_cutoff`) and T-051 (`tests/test_server_ops.py::test_T051_preflight_op`, which uses `pf_no_ground`). T-016 and T-017 are not affected: `pf_no_dc_path` and `pf_shorted_rail` are valid and pass on their own.
- Frozen files involved: `tests/fixtures/make_fixtures.py` and the four generated files `tests/fixtures/circuits/pf_no_ground.schx`, `pf_no_input.schx`, `pf_no_output.schx`, `pf_bjt_cutoff.schx`. Nothing has been edited.

## Evidence

1. CI at head 680aaca (https://github.com/qualitycoding/pedal-designer/runs/153501708170, Windows; the ubuntu run reads the same files). The `fail-detail` annotations show `pd preflight` exiting 4 for each of the four fixtures, for example:
   `pf_no_input.schx is not well-formed XML: The 'Schematic' start tag on line 2 position 2 does not match the end tag of 'Element'. Line 3, position 5.`
   The other three give the same message at line 33 (`pf_no_ground`), line 18 (`pf_no_output`) and line 36 (`pf_bjt_cutoff`).
2. Independently of the implementation, Python's `xml.dom.minidom` rejects the same four files with `mismatched tag` at the same lines, and accepts every other `pf_*.schx`.
3. Cause, in `make_fixtures.py`: `elements()` finds an element with the non-greedy pattern `  <Element .*?(?:/>|</Element>)\n`. For a symbol, which is `<Element ...>` / `<Component ... />` / `</Element>` over three lines, the match ends at the Component's own `/>`, so `without()` removes only the first two lines and leaves the line `  </Element>` behind. Running the unmodified generator in a scratch copy reproduces all four committed files byte for byte.
4. The reading as a test defect, not an implementation defect: T-043 requires `pd preflight` to refuse a file whose tags do not match (exit 4). The four fixtures cannot both be refused there and also report `NO_GROUND`, `NO_INPUT`, `NO_OUTPUT` and `BJT_CUTOFF` here. The implementation was not loosened to accept them.

## Proposed fix (for the planner or the repository owner)

In `make_fixtures.py` change the pattern in `elements()` to one that takes a whole element, either a one-line `<Element ... />` or everything up to the closing `  </Element>` line:

    return re.findall(r'  <Element [^\n]*/>\n|  <Element [^\n]*[^/]>\n.*?\n  </Element>\n', text, re.S)

then run `python make_fixtures.py` in `tests/fixtures` and regenerate `tests/FROZEN_MANIFEST.sha256`.

Checked in a scratch copy outside the repository: exactly the four files above change, each becomes well-formed and has one `<Element>` fewer than `rc2.schx` (for `pf_bjt_cutoff`, one fewer than `ce_amp.schx`); `pf_no_dc_path`, `pf_shorted_rail`, `pf_bad_value`, `pf_bad_diode` and `ts9_log` are byte-identical to the committed files.

## State of work

S-007's code (`Preflight`, `PreflightService`, `pd preflight`, the `preflight.run` op) is committed and compiled in CI. T-012, T-018, T-043 and T-044 pass on both runners, and so do the S-008 tests T-040, T-041, T-042, T-045 and T-052. S-007 cannot be marked done until the five items above can pass, so the step is halted here. Whether `BJT_CUTOFF` fires on the corrected `pf_bjt_cutoff` is not yet known.

## Resolution (2026-12-16)

The owner approved the proposed fix in chat ("Yes, approved"). It was applied as described, recorded as DEV-008, and only the five affected manifest lines changed. The check is the next CI run: T-013, T-014, T-015, T-019 and T-051 must pass on both runners.
