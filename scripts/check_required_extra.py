#!/usr/bin/env python3
"""Check the tests_extra results against ci/required_extra.txt (plan/DECISIONS.md D-016, "Required tests_extra").

Usage: check_required_extra.py <junit-extra.xml> <required_extra.txt>

required_extra.txt holds, one per line (blank lines and lines starting with '#' are ignored):
  <node id> <runner|any>                       the testcase must be passed on that runner (a skip is a failure)
  skip-ok: <node id> <runner> <reason>         the testcase may be skipped on that runner; the reason is required
A node id is `<classname>::<name>` as it appears in the JUnit file. The runner is compared with RUNNER_CLASS.

Fails when a listed testcase is not passed on its runner; when any other tests_extra testcase is skipped without a
skip-ok line for its node id and runner; when a skip-ok line has no node id or no reason; or when the JUnit file
reports no testcases while tests_extra/ holds test_*.py files.
"""
import os
import pathlib
import sys
import xml.etree.ElementTree as ET


def parse_required(path):
    required, skip_ok, problems = [], [], []
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("skip-ok:"):
            body = line[len("skip-ok:"):].strip()
            # the node id may contain spaces inside [...]; the runner is the first token after the closing bracket
            if "::" not in body:
                problems.append(f"{path}:{n}: skip-ok without a node id")
                continue
            node, rest = split_node(body)
            fields = rest.split(None, 1)
            if len(fields) < 2 or not fields[1].strip():
                problems.append(f"{path}:{n}: skip-ok needs a runner and a reason")
                continue
            skip_ok.append((node, fields[0]))
        else:
            node, rest = split_node(line)
            runner = rest.strip() or "any"
            required.append((node, runner))
    return required, skip_ok, problems


def split_node(text):
    """Split '<node id> <rest>' where the node id ends at the last ']' of a parametrised id, else at the first space."""
    if "[" in text and "]" in text:
        i = text.rindex("]")
        # only treat the bracket as part of the node id when no whitespace-separated field precedes '::'
        return text[: i + 1], text[i + 1:]
    node, _, rest = text.partition(" ")
    return node, rest


def main(argv):
    if len(argv) != 3:
        print("usage: check_required_extra.py <junit-extra.xml> <required_extra.txt>", file=sys.stderr)
        return 2
    junit, req = pathlib.Path(argv[1]), pathlib.Path(argv[2])
    runner = os.environ.get("RUNNER_CLASS", "")
    problems = []
    required, skip_ok, bad = parse_required(req) if req.is_file() else ([], [], [f"{req} is missing"])
    problems.extend(bad)
    results = {}
    if junit.is_file():
        for case in ET.parse(junit).getroot().iter("testcase"):
            node = f'{case.get("classname", "")}::{case.get("name", "")}'
            if case.find("failure") is not None or case.find("error") is not None:
                results[node] = "failed"
            elif case.find("skipped") is not None:
                results[node] = "skipped"
            else:
                results[node] = "passed"
    else:
        problems.append(f"{junit} is missing")
    extra_dir = pathlib.Path("tests_extra")
    if junit.is_file() and not results and extra_dir.is_dir() and any(extra_dir.glob("test_*.py")):
        problems.append("tests_extra holds test files but the JUnit file reports 0 testcases")
    for node, where in required:
        if where not in ("any", runner):
            continue
        state = results.get(node, "missing")
        if state != "passed":
            problems.append(f"required testcase is {state} on {runner}: {node}")
    allowed_skips = {(n, r) for n, r in skip_ok}
    required_here = {n for n, where in required if where in ("any", runner)}
    for node, state in results.items():
        if state == "skipped" and node not in required_here and (node, runner) not in allowed_skips:
            problems.append(f"skipped without a skip-ok line for {runner}: {node}")
    for p in problems:
        print(f"check_required_extra: {p}", file=sys.stderr)
    if not problems:
        print(f"tests_extra ok on {runner or '?'}: {len(results)} testcases, {len(required)} required lines")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
