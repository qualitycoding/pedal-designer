"""Checks of the pd command that the frozen suite does not make (S-003). Run by CI beside tests/; each testcase is
listed in ci/required_extra.txt with its runner (plan/DECISIONS.md D-016)."""
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tests"))
import pytest  # noqa: E402
from conftest import CIRCUITS, pd, pd_command, pd_ok  # noqa: E402


def clean_env(**extra):
    env = dict(os.environ)
    for name in ("PD_SETTINGS_DIR", "HOME", "XDG_CONFIG_HOME", "APPDATA", "LOCALAPPDATA"):
        env.pop(name, None)
    env.update(extra)
    return env


UPSTREAM_SETTINGS = {"simulationDefaults": {"oversample": 4, "iterationCap": 32, "resampling": "sinc",
                                            "potSmoothingMs": 5, "switchSmoothingMs": 5}}


def defaults_of(result_json):
    return result_json["simulationDefaults"]


@pytest.mark.skipif(os.name == "nt", reason="on Windows .NET resolves ApplicationData through SHGetKnownFolderPath, "
                    "which ignores APPDATA, so the redirect cannot work there")
def test_settings_folder_is_not_spiceforges():
    """Without PD_SETTINGS_DIR the server reads its settings from a PedalDesigner folder, not from the upstream
    SpiceForge one: an upstream file holding 4x, cap 32 and sinc must not reach the defaults (D-003, PM2-01)."""
    with tempfile.TemporaryDirectory() as home:
        upstream = pathlib.Path(home) / ".config" / "SpiceForge"
        upstream.mkdir(parents=True)
        (upstream / "server-settings.json").write_text(json.dumps(UPSTREAM_SETTINGS), encoding="utf-8")
        env = clean_env(HOME=home, XDG_CONFIG_HOME=str(pathlib.Path(home) / ".config"))
        out = pd_ok("server-op", "settings.get", "--args", "{}", env=env)
        d = defaults_of(out)
        assert (d["oversample"], d["iterationCap"], d["resampling"]) == (8, 8, "linear"), d


def test_settings_dir_override_is_honoured():
    """PD_SETTINGS_DIR names the folder holding server-settings.json (test isolation, AA-25)."""
    with tempfile.TemporaryDirectory() as folder:
        mine = {"simulationDefaults": {"oversample": 2, "iterationCap": 5, "resampling": "sinc"}}
        (pathlib.Path(folder) / "server-settings.json").write_text(json.dumps(mine), encoding="utf-8")
        out = pd_ok("server-op", "settings.get", "--args", "{}", env=clean_env(PD_SETTINGS_DIR=folder))
        d = defaults_of(out)
        assert (d["oversample"], d["iterationCap"], d["resampling"]) == (2, 5, "sinc"), d


def test_controls_lists_the_fuzz_face_pots():
    out = pd_ok("controls", CIRCUITS / "fuzz_face.schx")
    assert out["pots"], out
    for pot in out["pots"]:
        assert set(pot) >= {"name", "position", "sweep"}
        assert 0.0 <= pot["position"] <= 1.0
    assert isinstance(out["switches"], list)


def test_unregistered_command_exits_2_not_3():
    r = pd("no-such-command")
    assert r.returncode == 2, (r.returncode, r.stdout, r.stderr)
    assert isinstance(r.json, dict) and "error" in r.json


def test_server_op_unknown_op_is_an_input_error():
    r = pd("server-op", "no.such.op", "--args", "{}", env=clean_env(PD_SETTINGS_DIR=tempfile.gettempdir()))
    assert r.returncode == 4, (r.returncode, r.stdout, r.stderr)
    assert isinstance(r.json, dict) and "error" in r.json


def test_serve_prints_its_url_and_serves_the_editor():
    """pd serve prints `URL: <url>` once listening, the editor is served from wwwroot, and the server stops with
    the command."""
    with tempfile.TemporaryDirectory() as settings:
        import socket
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        env = clean_env(PD_SETTINGS_DIR=settings)
        proc = subprocess.Popen(pd_command() + ["serve", "--port", str(port)], stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, encoding="utf-8", env=env)
        try:
            deadline = time.time() + 120
            url = None
            while time.time() < deadline:
                line = proc.stdout.readline()
                if not line:
                    break
                m = re.match(r"URL: (http://\S+)", line.strip())
                if m:
                    url = m.group(1)
                    break
            assert url, "pd serve printed no URL: " + (proc.stderr.read() if proc.poll() is not None else "still running")
            assert url.startswith(f"http://127.0.0.1:{port}/")
            body = urllib.request.urlopen(url, timeout=30).read().decode("utf-8")
            assert "No front end found" not in body, body[:300]
            assert "<html" in body.lower()
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    proc.kill()
