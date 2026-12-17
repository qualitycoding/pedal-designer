# Environment

Every pin below was looked up on 2026-12-10 (protocol 1.3.6). "Planning sandbox only" marks a fact observed in the planning sandbox; each step that depends on one carries a fallback.

## Upstream code (pinned commits)

| Component | Source | Pin | Existence check | Licence (read where) |
|---|---|---|---|---|
| SpiceForge (fork base) | https://github.com/mikeoliphant/SpiceForge | commit `73b0f3f04f512b176db4f7f6ab7d9587c00e26bd` (HEAD on 2026-12-10, one commit after tag `v0.1.0` = `1eafd8b0b39703564d3015d9cd2de18274c2aaa0`) | `git ls-remote` HEAD; clone read | MIT (LICENSE) |
| LiveSPICE fork (SpiceForge submodule `Dependencies/LiveSPICE`) | https://github.com/mikeoliphant/LiveSPICE | `b4403c107a989813409424651eddfd400472f953` (the commit the SpiceForge pin records) | submodule checkout | MIT (LICENSE) |
| ComputerAlgebra (nested submodule) | https://github.com/dsharlet/ComputerAlgebra | `20634f1c2465471133abb166a26b321e0003fe5b` | `git submodule status` | MIT (LICENSE) |
| AudioPlugSharp (SpiceForge submodule) | https://github.com/mikeoliphant/AudioPlugSharp | as recorded by the SpiceForge pin; HEAD on 2026-12-10 was `4701cd9f0739723248f0da08be249e067dfd6b20`, tag v0.8.0 `3875208f6f1640474900ecfa071807b8aaae231b` | `git ls-remote` | MIT (LICENSE) |
| iPlug2 (export shell) | https://github.com/iPlug2/iPlug2 | commit `533d99def597952eb046becd70c86adc34090ff2` (HEAD 2026-12-10; no stable release tag exists: newest tags `v1.0.0-beta` -> `b1aac7ecd6778b37599b90d1d32766545fc2010f` is old) | `git ls-remote` | Zlib-style (LICENSE.txt) |
| VST3 SDK | https://github.com/steinbergmedia/vst3sdk | tag `v3.8.1_build_84` = `3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96` | `git ls-remote --tags` | MIT (LICENSE.txt) |
| pluginval | https://github.com/Tracktion/pluginval | tag `v1.0.4` (tag object `c6dfeaeac8e729c468d2b43a739e19ef4be922e1`, commit `ed19c2c16b57a6d94db391bea3ef4a80b769d5bf`); Linux asset `pluginval_Linux.zip` SHA-256 `c01c49d8063965c4c2dea8324468336768f5c9139e0b1caebde14c2400b55352`, Windows asset `pluginval_Windows.zip` SHA-256 `c08e61ce3b96db41636f8ec7e76f4c7e2c13ebdac7fa1b5a1f52b4f32ec715ab` (knowledge items K-20261007T160010Z-c-010 and -c-012) | `git ls-remote --tags` | GPL-3.0 (tool only, not linked or shipped) |

## Toolchains

| Tool | Version | Where | Verified |
|---|---|---|---|
| .NET SDK | 10.0.x; planning sandbox has 10.0.115 from Ubuntu package `dotnet-sdk-10.0` 10.0.115-0ubuntu1~24.04.1 | CI: `actions/setup-dotnet@0f4a354dd5547a28c70b7853dbd95d5b67886e73` (v6.1.0) with `dotnet-version: 10.0.x`, as SpiceForge's own build.yml does | apt install ran (planning sandbox only); SpiceForge CI uses the same `10.0.x` |
| Node.js | 22 (SpiceForge README minimum) | `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` (v7.2.0) with `node-version: 22` | tag exists |
| CMake | >= 3.20 (AudioPlugSharp adapters; iPlug2 docs) | runner images; planning sandbox `/usr/bin/cmake` | present |
| C++ compiler | g++ (Ubuntu 24.04, C++17) on Linux; MSVC from Visual Studio 2022 on `windows-2022` | runner images | iPlug2's own CI builds on windows-2022 (C-023) |
| ngspice | 42 (`ngspice` 42+ds-3build1, Ubuntu 24.04) | `sudo apt-get install -y ngspice` in CI; planning sandbox installed | SP01, SP02 ran (C-012) |
| Python | 3.12 or later (planning sandbox 3.13.18) with numpy and pytest from PyPI | `pip install -r tests/requirements.txt` | see below |
| soundfile (Python) | 0.14.0 (PyPI, SP04) | S-LISTEN only, installed separately from tests/requirements.txt | installed and used in SP04 |
| Playwright for Python | pinned in tests/requirements.txt; browsers installed with `python -m playwright install --with-deps chromium` in CI only | CI | planning sandbox cannot download browsers (host not probed: S-012 On failure) |

`tests/requirements.txt` (exact pins, looked up on PyPI on 2026-12-10 by the commands in [research/spikes/sp03-pins/pins.out](https://github.com/qualitycoding/pedal-designer/tree/gen-20261210T175941Z-pedal-designer/research/spikes/sp03-pins/pins.out)):

```
numpy==2.5.5
pytest==9.2.0
playwright==1.65.3
```

## CI runners and actions (protocol 3.9)

| Purpose | Label | Existence check |
|---|---|---|
| Linux x64 | `ubuntu-24.04` | runner-images README @1937559 line 25 |
| Windows x64 | `windows-2022` (Visual Studio 2022, matching iPlug2's CI; `windows-2025` carries VS 2026, K-20261007T160024Z-c-025) | runner-images README @1937559 line 36 |

| Action | Pin |
|---|---|
| actions/checkout | `3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1) |
| actions/setup-dotnet | `0f4a354dd5547a28c70b7853dbd95d5b67886e73` (v6.1.0) |
| actions/setup-node | `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` (v7.2.0) |
| actions/setup-python | `5fda3b95a4ea91299a34e894583c3862153e4b97` (v7.0.0; K-20261007T160018Z-c-019; breaking change: no pip-install input) |
| actions/upload-artifact | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` (v7.0.2) |
| actions/cache | `55cc8345863c7cc4c66a329aec7e433d2d1c52a9` (v6.1.0) |

Every workflow step that pipes uses `shell: bash` with `set -euo pipefail` (skill ci-gate-must-be-able-to-fail rule 3).

## Hosts the plan depends on (probe record, planning sandbox only)

| URL probed | Planning sandbox 2026-12-10 | Used by | Fallback |
|---|---|---|---|
| https://github.com/qualitycoding/pedal-designer (git ls-remote) | reachable | clone, push | none needed |
| https://api.github.com/repos/qualitycoding/pedal-designer | 200 unauthenticated | check runs and annotations (D-016) | implementer writes BLOCKED.md (AA-11) |
| https://api.nuget.org/v3/index.json | refused (403) | `dotnet restore` | restore in CI only (D-009) |
| http://archive.ubuntu.com/ubuntu/ | reachable | dotnet-sdk-10.0, ngspice | CI runner apt |
| https://pypi.org/simple/pytest/ | 200 | numpy, pytest, playwright | none needed |
| https://playwright.azureedge.net/ | not probed | Chromium for T-060 to T-062 | CI only |
| https://github.com/Tracktion/pluginval/releases/download/v1.0.4/pluginval_Linux.zip | not probed (release download) | pluginval | CI only |
| https://github.com/qualitycoding/skills (git ls-remote; commit 43f4395) | reachable (cloned 2026-12-10) | S-LISTEN scripts | BLOCKED.md (S-000 action 4) |

## iPlug2 Linux build packages (from iPlug2 .github/workflows/cmake-ci.yml lines 975-998 at 533d99d, read 2026-12-10; PM-28)

`ninja-build xvfb xauth xfonts-base libgl1-mesa-dri pkg-config libgdk-pixbuf-2.0-dev libglib2.0-dev libgtk-3-dev libfreetype-dev libfontconfig-dev libasound2-dev libjack-jackd2-dev libpulse-dev libgl-dev libx11-dev libx11-xcb-dev libxcb1-dev libxi-dev libxext-dev libxrender-dev libxrandr-dev libxfixes-dev libxcursor-dev`, installed with `sudo apt-get install -y --no-install-recommends`.

## Setup commands

Planning sandbox (executed 2026-12-10, exit 0): `apt-get update && apt-get install -y dotnet-sdk-10.0 ngspice`; `python3 -m pip install --break-system-packages numpy==2.5.5 pytest==9.2.0` (see [research/spikes/sp03-pins/pins.out](https://github.com/qualitycoding/pedal-designer/tree/gen-20261210T175941Z-pedal-designer/research/spikes/sp03-pins/pins.out)).

Implementer (S-000, Linux). Required everywhere (each must exit 0):

```
git --version
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip install -r tests/requirements.txt
```

Use `.venv/bin/python` explicitly in later commands (an `activate` does not persist between tool calls), with `PYTHONDONTWRITEBYTECODE=1`.

Required for local builds only (a failure means the CI-only route of D-009 is used and is logged, not a halt):

```
sudo apt-get update && sudo apt-get install -y ngspice
if ! dotnet --version | grep -q '^10\.'; then echo "dotnet 10 missing"; exit 1; fi
if ! cmake --version | head -1 | grep -Eq 'version (3\.(2[0-9]|[3-9][0-9])|[4-9]\.)'; then echo "cmake >= 3.20 missing"; exit 1; fi
if ! command -v g++; then echo "g++ missing"; exit 1; fi
```

On Windows the same commands run under `bash` (Git Bash), with `.venv/Scripts/python` in place of `.venv/bin/python`.
