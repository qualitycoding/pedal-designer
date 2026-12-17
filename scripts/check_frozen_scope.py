#!/usr/bin/env python3
"""Check the scope of the frozen suite (plan/DECISIONS.md D-016, "Scope of the frozen suite").

Usage: check_frozen_scope.py <junit.xml>   (run from the repository root)

Fails when
  * `git ls-files tests` (minus the manifest) differs from the manifest's file list;
  * a root pytest.ini, a pyproject.toml with [tool.pytest, a setup.cfg with [tool:pytest], a tox.ini with [pytest]
    or a root conftest.py exists (each could change what the frozen suite runs);
  * the JUnit file is missing, reports any skipped testcase, or has fewer than EXPECTED testcases whose classname
    starts with exactly "tests.".
"""
import pathlib
import subprocess
import sys
import xml.etree.ElementTree as ET

EXPECTED = 99
MANIFEST = "tests/FROZEN_MANIFEST.sha256"


def manifest_files(root):
    files = set()
    for line in (root / MANIFEST).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, _, name = line.partition("  ")
        files.add(name.strip().lstrip("*"))
    return files


def tracked_files(root):
    out = subprocess.run(["git", "ls-files", "tests"], cwd=root, check=True, capture_output=True, text=True).stdout
    return {n for n in out.splitlines() if n and n != MANIFEST}


def stray_config(root):
    problems = []
    if (root / "pytest.ini").exists():
        problems.append("pytest.ini at the root")
    if (root / "conftest.py").exists():
        problems.append("conftest.py at the root")
    for name, marker in (("pyproject.toml", "[tool.pytest"), ("setup.cfg", "[tool:pytest]"), ("tox.ini", "[pytest]")):
        p = root / name
        if p.is_file() and marker in p.read_text(encoding="utf-8", errors="replace"):
            problems.append(f"{name} configures pytest")
    return problems


def main(argv):
    if len(argv) != 2:
        print("usage: check_frozen_scope.py <junit.xml>", file=sys.stderr)
        return 2
    root = pathlib.Path.cwd()
    problems = []
    listed, tracked = manifest_files(root), tracked_files(root)
    for name in sorted(tracked - listed):
        problems.append(f"tracked under tests/ but not in the manifest: {name}")
    for name in sorted(listed - tracked):
        problems.append(f"in the manifest but not tracked: {name}")
    problems.extend(stray_config(root))
    junit = pathlib.Path(argv[1])
    if not junit.is_file():
        problems.append(f"{junit} is missing")
    else:
        cases = [c for c in ET.parse(junit).getroot().iter("testcase") if c.get("classname", "").startswith("tests.")]
        skipped = [c.get("name") for c in cases if c.find("skipped") is not None]
        if skipped:
            problems.append(f"skipped frozen testcases: {skipped[:5]}")
        if len(cases) < EXPECTED:
            problems.append(f"only {len(cases)} testcases under tests/, expected at least {EXPECTED}")
    for p in problems:
        print(f"check_frozen_scope: {p}", file=sys.stderr)
    if not problems:
        print(f"frozen scope ok: {len(tracked)} files, at least {EXPECTED} testcases")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
