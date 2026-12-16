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


def _refused(path, *extra_args):
    """Every command that reads a schematic must refuse a hostile file with exit 4 and a JSON error, never crash (exit 6, a signal)."""
    for args in (("preflight", path), ("controls", path), ("export", "emit", path, "--out", path.parent / (path.stem + "_out"), "--name", "Hostile")):
        r = pd(*args, timeout=120)
        assert r.returncode == 4, (path.name, args[0], r.returncode, r.stdout[-300:], r.stderr[-300:])
        assert r.json and r.json.get("error"), (path.name, args[0], r.stdout[-300:], r.stderr[-300:])


def test_deeply_nested_elements_are_refused_not_a_stack_overflow(tmp_path):
    depth = 20000
    design = tmp_path / "deep.schx"
    design.write_text('<?xml version="1.0"?><Schematic Name="" Description="" PartNumber="">' + "<a>" * depth + "</a>" * depth + "</Schematic>", encoding="utf-8")
    _refused(design)


def test_invalid_utf8_and_utf16_without_a_bom_are_refused(tmp_path):
    good = '<?xml version="1.0" encoding="utf-8"?><Schematic Name="" Description="" PartNumber=""></Schematic>'
    bad_utf8 = tmp_path / "badutf8.schx"
    bad_utf8.write_bytes(good.encode("utf-8").replace(b'Name=""', b'Name="\xff\xfe\xfd"'))
    _refused(bad_utf8)
    wrong_declared = tmp_path / "utf16nobom.schx"
    wrong_declared.write_bytes(good.encode("utf-16-le"))
    _refused(wrong_declared)


def test_empty_and_binary_files_are_refused(tmp_path):
    empty = tmp_path / "empty.schx"
    empty.write_bytes(b"")
    _refused(empty)
    binary = tmp_path / "binary.schx"
    binary.write_bytes(bytes(range(256)) * 64)
    _refused(binary)


def test_a_folder_and_a_missing_file_are_input_errors_not_crashes(tmp_path):
    folder = tmp_path / "folder.schx"
    folder.mkdir()
    _refused(folder)
    _refused(tmp_path / "missing.schx")
