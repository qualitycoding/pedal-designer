"""S-012 (plan/PLAN.md): the editor's export dialog, block capture and My Blocks, in a real browser (lesson
L-20261128T175500Z: page glue needs a test that runs the page). Each testcase is listed in ci/required_extra.txt. The frozen
T-060 to T-062 (tests/test_ui_smoke.py) cover the test ids, RKM entry, the pre-flight panel and the presence of the dialog."""
import json
import os
import pathlib
import re
import socket
import subprocess
import sys
import tempfile
import time

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tests"))
from conftest import CIRCUITS, pd, pd_command, pd_ok  # noqa: E402

WEB = pathlib.Path(__file__).resolve().parent.parent / "SpiceForgeWebUI"


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def start_server(env=None):
    proc = subprocess.Popen(pd_command() + ["serve", "--port", str(free_port())], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    url, deadline, seen = None, time.time() + 120, []
    while time.time() < deadline:
        line = proc.stdout.readline()
        if not line:
            break
        seen.append(line)
        m = re.match(r"URL: (\S+)", line)
        if m:
            url = m.group(1)
            break
    if url is None:
        proc.kill()
        pytest.fail("pd serve did not print its URL: " + "".join(seen)[-800:])
    return proc, url


@pytest.fixture
def server():
    proc, url = start_server()
    yield url
    proc.terminate()
    proc.wait(timeout=30)


@pytest.fixture
def page(server):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page()
        pg.goto(server)
        yield pg
        browser.close()


def open_fixture(page, name):
    page.get_by_test_id("open-file-input").set_input_files(str(CIRCUITS / f"{name}.schx"))
    page.get_by_test_id("symbol-R1").wait_for(timeout=30000)


def test_page_decisions_unit_test_passes():
    """The pure decisions behind the dialogs (SpiceForgeWebUI/test/pedal.ts): capturable selections, names, the settings comparison."""
    npm = "npm.cmd" if sys.platform == "win32" else "npm"
    r = subprocess.run([npm, "run", "test:pedal"], cwd=WEB, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-1500:]
    assert "pedal: all checks passed" in r.stdout


def test_export_dialog_without_a_simulation_shows_matching_settings_and_enables_build(page):
    open_fixture(page, "rc2")
    page.get_by_test_id("export-open").click()
    settings = page.get_by_test_id("export-settings")
    page.wait_for_function("document.querySelector('[data-testid=export-settings]').textContent.includes('Preview runs at')", timeout=30000)
    assert settings.inner_text().startswith("Preview runs at 8x, linear, cap 8; the export uses 8x, linear, cap 8."), settings.inner_text()
    assert page.get_by_test_id("export-confirm").is_hidden()
    assert page.get_by_test_id("export-name").input_value() == "rc2"
    assert page.get_by_test_id("export-build").is_enabled()


def test_export_dialog_warns_when_the_simulation_runs_at_4x_sinc_and_keeps_build_disabled(page):
    """PLAN.md S-012 action 4 (D-003): a simulation configured to 4x/sinc is compared with the export's 8x, linear, cap 8; Build stays
    disabled until the difference is confirmed."""
    open_fixture(page, "rc2")
    page.get_by_role("button", name="Simulate").click()
    page.get_by_test_id("sim-oversample").wait_for(timeout=60000)
    page.get_by_test_id("sim-oversample").select_option("4")
    page.get_by_test_id("sim-resampling").select_option("sinc")
    page.wait_for_timeout(1500)  # the simulation rebuilds with the new settings
    page.get_by_test_id("export-open").click()
    page.wait_for_function("document.querySelector('[data-testid=export-settings]').textContent.includes('Preview runs at')", timeout=30000)
    text = page.get_by_test_id("export-settings").inner_text()
    assert "Preview runs at 4x, sinc" in text and "the export uses 8x, linear, cap 8" in text, text
    assert page.get_by_test_id("export-confirm").is_visible()
    assert page.get_by_test_id("export-build").is_disabled()
    page.get_by_test_id("export-confirm").check()
    assert page.get_by_test_id("export-build").is_enabled()
    page.get_by_test_id("export-confirm").uncheck()
    assert page.get_by_test_id("export-build").is_disabled()


def test_export_dialog_refuses_a_bad_name(page):
    open_fixture(page, "rc2")
    page.get_by_test_id("export-open").click()
    page.wait_for_function("document.querySelector('[data-testid=export-settings]').textContent.includes('Preview runs at')", timeout=30000)
    page.get_by_test_id("export-name").fill("9 lives")
    assert page.get_by_test_id("export-build").is_disabled()
    page.get_by_test_id("export-name").fill("Nine lives")
    assert page.get_by_test_id("export-build").is_enabled()


def test_capture_block_adds_it_to_my_blocks(page):
    open_fixture(page, "rc2")
    page.get_by_test_id("symbol-R2").click()
    page.get_by_test_id("symbol-C2").click(modifiers=["Control"])
    assert page.get_by_test_id("block-capture").is_enabled()
    page.get_by_test_id("block-capture").click()
    name = f"Block {int(time.time())}"
    page.get_by_test_id("block-name").fill(name)
    page.get_by_test_id("block-capture-go").click()
    page.get_by_test_id(f"block-{name}").wait_for(timeout=30000)


def test_capture_block_is_disabled_when_the_input_is_selected(page):
    open_fixture(page, "rc2")
    page.get_by_test_id("symbol-R1").click()
    assert page.get_by_test_id("block-capture").is_enabled()
    page.get_by_test_id("symbol-V1").click(modifiers=["Control"])
    assert page.get_by_test_id("block-capture").is_disabled()


def test_engine_settings_of_an_unknown_simulation_is_not_found():
    """export.engineSettings takes the id of a running simulation (D-003); one that is not running is refused, not answered with defaults."""
    env = dict(os.environ, PD_SETTINGS_DIR=tempfile.gettempdir())
    r = pd("server-op", "export.engineSettings", "--args", json.dumps({"sim": "s99"}), env=env)
    assert r.returncode != 0 and "no running simulation" in r.stdout + r.stderr, (r.returncode, r.stdout[-300:], r.stderr[-300:])
    ok = pd_ok("server-op", "export.engineSettings", "--args", json.dumps({}), env=env)
    assert ok["export"] == {"oversample": 8, "iteration_cap": 8, "resampling": "linear"}, ok


def test_file_parse_reads_a_schematic_from_its_text():
    """file.parse (the editor's hidden file input): the same document as file.read, from the text; a non-schematic is refused."""
    env = dict(os.environ, PD_SETTINGS_DIR=tempfile.gettempdir())
    text = (CIRCUITS / "rc2.schx").read_text(encoding="utf-8")
    parsed = pd_ok("server-op", "file.parse", "--args", json.dumps({"text": text, "name": "rc2.schx"}), env=env)
    read = pd_ok("server-op", "file.read", "--args", json.dumps({"path": str(CIRCUITS / "rc2.schx")}), env=env)
    assert parsed["document"] == read["document"]
    bad = pd("server-op", "file.parse", "--args", json.dumps({"text": "<Foo/>", "name": "foo.schx"}), env=env)
    assert bad.returncode != 0 and "isn't a schematic" in bad.stdout + bad.stderr, (bad.returncode, bad.stdout[-300:])


@pytest.mark.skipif(sys.platform == "win32", reason="on Windows the tools come from Visual Studio, not from PATH (PM2-12)")
def test_export_dialog_lists_the_missing_tools_in_plain_words(tmp_path):
    """PLAN.md S-012 action 4: a build that finds no toolchain (exit 5 on the command line, T-025) is shown in the dialog as a list of what is missing."""
    from playwright.sync_api import sync_playwright

    env = dict(os.environ, PATH=str(tmp_path / "empty"))
    proc, url = start_server(env)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(url)
            open_fixture(page, "rc2")
            page.get_by_test_id("export-open").click()
            page.wait_for_function("document.querySelector('[data-testid=export-settings]').textContent.includes('Preview runs at')", timeout=30000)
            page.get_by_test_id("export-out").fill(str(tmp_path / "out"))
            page.get_by_test_id("export-build").click()
            result = page.get_by_test_id("export-result")
            result.get_by_text("missing tools").wait_for(timeout=60000)
            text = result.inner_text()
            assert "cmake" in text and "C++ compiler" in text, text
            assert "already written" in text, text
            assert (tmp_path / "out" / "rc2" / "export.json").exists()
            browser.close()
    finally:
        proc.terminate()
        proc.wait(timeout=30)
