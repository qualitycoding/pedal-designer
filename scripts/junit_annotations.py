#!/usr/bin/env python3
"""Print GitHub check-run annotations that list the frozen test ids that passed and failed (plan/DECISIONS.md D-016).

Usage: junit_annotations.py <junit.xml> [<junit-extra.xml>]

Test ids come from the T(\\d{3}) tokens in a testcase's function name (the text before any '['). A range written
T<a>_to_T<b> or T<a>_T<b> stands for every id from a to b. An id is listed as passed only when every testcase that
carries it passed; any failed or errored testcase puts the id in failed. Each annotation carries the head SHA
(GITHUB_SHA). Long id lists are split over several notices; the size limit per notice is our own (MAX_MESSAGE),
because GitHub's workflow-commands page states none (docs/ci/ANNOTATION_LIMITS.md), and the script fails if one
message could not be kept under it.

Only testcases whose classname starts with exactly "tests." carry frozen ids. The optional second file is the
tests_extra JUnit file; it adds extra-passed and extra-skipped annotations that list testcase names.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

MAX_MESSAGE = 1000
TOKEN = re.compile(r"T(\d{3})(?:_(?:to_)?T(\d{3}))?")


def ids_in(function_name):
    found = []
    for m in TOKEN.finditer(function_name):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        if b < a:
            a, b = b, a
        found.extend(range(a, b + 1))
    return found


def outcome(case):
    if case.find("failure") is not None or case.find("error") is not None:
        return "failed"
    if case.find("skipped") is not None:
        return "skipped"
    return "passed"


def frozen_ids(path):
    status = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        if not case.get("classname", "").startswith("tests."):
            continue
        base = case.get("name", "").split("[", 1)[0]
        result = outcome(case)
        for i in ids_in(base):
            status.setdefault(i, []).append(result)
    passed, failed = [], []
    for i in sorted(status):
        results = status[i]
        (passed if all(r == "passed" for r in results) else failed).append(i)
    return passed, failed


def chunks(prefix, items):
    """Yield messages of at most MAX_MESSAGE characters, each starting with prefix."""
    current = prefix
    for item in items:
        if len(prefix) + 1 + len(item) > MAX_MESSAGE:
            raise SystemExit(f"junit_annotations: a single entry is longer than {MAX_MESSAGE} characters: {item[:60]}...")
        if len(current) + 1 + len(item) > MAX_MESSAGE:
            yield current
            current = prefix
        current += " " + item
    yield current


def emit(title, sha, items):
    prefix = f"sha={sha}"
    for n, message in enumerate(chunks(prefix, items), 1):
        suffix = "" if n == 1 else f" part {n}"
        # '%', CR and LF are escaped as workflow commands require.
        message = message.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::notice title={title}{suffix}::{message}")


def extra_cases(path):
    passed, skipped = [], []
    for case in ET.parse(path).getroot().iter("testcase"):
        name = f'{case.get("classname", "")}::{case.get("name", "")}'
        result = outcome(case)
        if result == "passed":
            passed.append(name)
        elif result == "skipped":
            skipped.append(name)
    return passed, skipped


def failure_details(path, pattern, limit=10, width=2400):
    """The first lines of the failure message of up to `limit` failed testcases whose classname::name matches `pattern`
    (the diagnostic for a step: the runner's logs cannot be read, so the reason has to travel as an annotation)."""
    found = []
    for case in ET.parse(path).getroot().iter("testcase"):
        node = case.find("failure") if case.find("failure") is not None else case.find("error")
        name = f'{case.get("classname", "")}::{case.get("name", "")}'
        if node is None or not re.search(pattern, name):
            continue
        full = " ".join((node.text or node.get("message") or "").split())
        # a compiler's diagnostics come first: they are what the step needs and pytest's own wrapping is long
        lines = re.findall(r"\S+\(\d+\) : (?:error|warning) [CD]\d+: .{0,160}?(?=\s\S+\(\d+\) : |\s\S+:\d+:\d+: |$)|\S+:\d+:\d+: (?:error|warning): .{0,200}?(?=\s\S+\(\d+\) : |\s\S+:\d+:\d+: |$)", full)
        text = (" || ".join(dict.fromkeys(lines)) + " ## " if lines else "") + full
        found.append(f"{name.split('::', 1)[1]}: {text[:width]}")
        if len(found) == limit:
            break
    return found


def main(argv):
    if len(argv) not in (2, 3):
        print("usage: junit_annotations.py <junit.xml> [<junit-extra.xml>]", file=sys.stderr)
        return 2
    sha = os.environ.get("GITHUB_SHA", "unknown")
    passed, failed = frozen_ids(argv[1])
    emit("passed", sha, [f"T-{i:03d}" for i in passed])
    emit("failed", sha, [f"T-{i:03d}" for i in failed])
    pattern = os.environ.get("PD_FAIL_DETAIL", "")
    if pattern:
        for n, line in enumerate(failure_details(argv[1], pattern), 1):
            line = f"sha={sha} {line}".replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
            print(f"::notice title=fail-detail {n}::{line}")
    if len(argv) == 3 and os.path.isfile(argv[2]):
        ep, es = extra_cases(argv[2])
        emit("extra-passed", sha, ep)
        emit("extra-skipped", sha, es)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
