# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Editor smoke tests through a real browser (A-008; lesson L-20261128T175500Z: page glue needs a test that runs the
page script). They run in CI, where Playwright's Chromium is installed (plan/ENVIRONMENT.md). The server is started
by `pd serve --port <port>`, which prints one line `URL: <url>` once it is listening (plan/DECISIONS.md, Interfaces);
the page elements are found by the data-testid values listed in plan/DECISIONS.md, Interfaces, 'Editor test ids'."""
import re, socket, subprocess, time
import pytest
from conftest import CIRCUITS, pd_command

def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

@pytest.fixture
def server():
    port = free_port()
    proc = subprocess.Popen(pd_command() + ['serve', '--port', str(port)], stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    url, deadline, seen = None, time.time() + 120, []
    while time.time() < deadline:
        line = proc.stdout.readline()
        if not line:
            break
        seen.append(line)
        m = re.match(r'URL: (\S+)', line)
        if m:
            url = m.group(1); break
    if url is None:
        proc.kill()
        pytest.fail('pd serve did not print its URL: ' + ''.join(seen)[-800:])
    yield url
    proc.terminate()
    proc.wait(timeout=30)

@pytest.fixture
def page(server):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(server)
        yield pg
        b.close()

def open_fixture(page, name):
    page.get_by_test_id('open-file-input').set_input_files(str(CIRCUITS / f'{name}.schx'))
    page.get_by_test_id('schematic-canvas').wait_for(timeout=30000)

def test_T060_rkm_in_properties_panel(page):
    """T-060: typing 4k7 into a resistor's resistance field is accepted and shown as the canonical 4.7 kΩ form."""
    open_fixture(page, 'rc2')
    page.get_by_test_id('symbol-R1').click()
    field = page.get_by_test_id('property-Resistance')
    field.fill('4k7'); field.press('Enter')
    page.wait_for_timeout(1000)
    value = field.input_value()
    assert '4.7' in value and 'k' in value and field.get_attribute('aria-invalid') != 'true', value

def test_T061_preflight_panel_lists_errors(page):
    """T-061: opening a schematic without a ground and running pre-flight shows the NO_GROUND message."""
    open_fixture(page, 'pf_no_ground')
    page.get_by_test_id('preflight-run').click()
    panel = page.get_by_test_id('preflight-panel')
    panel.wait_for(timeout=30000)
    assert 'NO_GROUND' in panel.inner_text() or 'ground' in panel.inner_text().lower()

def test_T062_export_dialog_and_block_capture_present(page):
    """T-062: the export dialog opens with a name field, and selecting R2 and C2 enables 'Capture block'."""
    open_fixture(page, 'rc2')
    page.get_by_test_id('export-open').click()
    page.get_by_test_id('export-name').wait_for(timeout=10000)
    page.keyboard.press('Escape')
    page.get_by_test_id('symbol-R2').click()
    page.get_by_test_id('symbol-C2').click(modifiers=['Shift'])
    assert page.get_by_test_id('block-capture').is_enabled()
