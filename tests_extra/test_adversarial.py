"""S-ADVERSARIAL (plan/PLAN.md): inputs chosen to break the code. Each testcase here was a confirmed break (reviews/ADVERSARIAL_REVIEW.md);
each is listed in ci/required_extra.txt with its runner."""
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tests"))
from conftest import pd, pd_ok  # noqa: E402

LONG_FRACTION = "0." + "0" * 400 + "1p"


@pytest.mark.parametrize("text,unit", [("1e-400", "F"), ("1e-400 ohm", "ohm"), (LONG_FRACTION, "F")], ids=["exponent-F", "exponent-ohm", "long-fraction"])
def test_value_that_underflows_to_zero_is_refused(text, unit):
    """A typed value with a non-zero digit must not turn silently into a zero resistor or capacitor."""
    r = pd("value", "parse", text, "--unit", unit)
    assert r.returncode == 4, (r.returncode, r.stdout[-300:], r.stderr[-300:])
    assert "too small" in (r.stdout + r.stderr), (r.stdout[-300:], r.stderr[-300:])


@pytest.mark.parametrize("text,unit", [("0", "ohm"), ("0.0", "F"), ("0e-9", "H"), ("0R", "ohm")], ids=["0-ohm", "0.0-F", "0e-9-H", "0R-ohm"])
def test_a_real_zero_is_still_a_value(text, unit):
    j = pd_ok("value", "parse", text, "--unit", unit)
    assert j["value"] == 0
