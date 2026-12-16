#!/usr/bin/env python3
"""Check the xUnit results against ci/required_xunit.txt (plan/DECISIONS.md D-016, "xUnit").

Usage: check_xunit.py <required_xunit.txt> <results.trx> [<results.trx> ...]

required_xunit.txt holds, one per line (blank lines and lines starting with '#' are ignored):
  <FullyQualifiedName> <runner|any>
The runner is compared with RUNNER_CLASS. Fails when a TRX file is missing or holds no test results, when a listed test did not
pass on its runner, and when any test failed. Prints one `xunit-passed` notice annotation listing the passed required tests.
"""
import os
import pathlib
import sys
import xml.etree.ElementTree as ET

DETAIL = {}
NS = {"t": "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"}


def parse_required(path):
    required, problems = [], []
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if len(fields) != 2:
            problems.append(f"{path}:{n}: expected '<FullyQualifiedName> <runner|any>'")
            continue
        required.append((fields[0], fields[1]))
    return required, problems


def read_trx(path):
    """{fully qualified name: outcome} of one TRX file."""
    root = ET.parse(path).getroot()
    names = {}
    for unit in root.iterfind(".//t:UnitTest", NS):
        method = unit.find("t:TestMethod", NS)
        if method is not None:
            names[unit.get("id")] = f'{method.get("className")}.{method.get("name")}'
    results = {}
    for result in root.iterfind(".//t:UnitTestResult", NS):
        name = names.get(result.get("testId")) or result.get("testName")
        results[name] = result.get("outcome", "")
        message = result.find(".//t:ErrorInfo/t:Message", NS)
        if message is not None and message.text:
            DETAIL[name] = " ".join(message.text.split())[:1500]
    return results


def main(argv):
    if len(argv) < 3:
        print("usage: check_xunit.py <required_xunit.txt> <results.trx> [<results.trx> ...]", file=sys.stderr)
        return 2
    runner = os.environ.get("RUNNER_CLASS", "")
    required, problems = parse_required(pathlib.Path(argv[1]))
    results = {}
    for name in argv[2:]:
        path = pathlib.Path(name)
        if not path.is_file():
            problems.append(f"{path} is missing")
            continue
        found = read_trx(path)
        if not found:
            problems.append(f"{path} holds no test results")
        results.update(found)
    for name, outcome in sorted(results.items()):
        if outcome != "Passed":
            problems.append(f"{outcome or 'unknown'}: {name} {DETAIL.get(name, '')}".rstrip())
    passed = []
    for name, where in required:
        if where not in ("any", runner):
            continue
        if results.get(name) == "Passed":
            passed.append(name)
        else:
            problems.append(f"required test did not pass on {runner or '?'}: {name} ({results.get(name, 'missing')})")
    sha = os.environ.get("GITHUB_SHA", "unknown")
    print(f"::notice title=xunit-passed::sha={sha} {' '.join(passed)}")
    for p in problems:
        print(f"check_xunit: {p}", file=sys.stderr)
        print(f"::notice title=xunit-problem::sha={sha} {p}"[:3000])
    if not problems:
        print(f"xunit ok on {runner or '?'}: {len(results)} tests, {len(passed)} required")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
