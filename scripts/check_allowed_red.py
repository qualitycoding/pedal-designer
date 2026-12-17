#!/usr/bin/env python3
"""Fail the job when a failed or errored testcase is not accepted red (plan/DECISIONS.md D-016, "Accepted red").

Usage: check_allowed_red.py <junit.xml> [<junit-extra.xml>] <accepted_red.txt>
Run from the repository root. RUNNER_CLASS names the runner.

ci/accepted_red.txt, one entry per line (blank lines and '#' lines are ignored):
  <node id> owner-step: S-xxx
  <node id> gate: GATE-G-005-rN.md os: <runner|any> accepted: <json>
The node id is `tests/<file>.py::<name>` for the frozen suite (from the JUnit classname and name), or
`<classname>::<name>` for tests_extra. The JSON of a gate entry is
  {"assertion": "<failure text with every number replaced by #>", "db": [<dB figures in order>],
   "dict": {<figures of the dict in the message, by key>}}

Fails when
  * a failed or errored testcase has no entry (every tests_extra testcase counts, since none carries a T-id);
  * an owner-step entry's testcase passed, or its step has a `pass` row in EXECUTION_LOG.md (the entry is stale);
  * a gate entry's record does not exist with "Status: ANSWERED" and the response accept-as-risk;
  * a gate entry's testcase fails on another runner than the entry's, with another assertion, with a dB figure more
    than 3 dB worse, a mean_us_per_sample more than 10 % worse or an over_half_fraction more than 0.0005 worse
    (absolute), or with a message from which no figure can be read (a compile error, say). Other dict keys are ignored.
A missing JUnit file is a failure (junit-extra.xml only when tests_extra/ holds test_*.py files).
"""
import ast
import json
import os
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

DB_TOLERANCE = 3.0
MEAN_FACTOR = 1.10
OVER_HALF_TOLERANCE = 0.0005
NUMBER = re.compile(r"(?<![\w.-])-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?!\w)")
DB_FIGURE = re.compile(r"(-?\d+(?:\.\d+)?)\s*dB")


def node_id(case):
    cls, name = case.get("classname", ""), case.get("name", "")
    if cls.startswith("tests."):
        return "tests/" + cls[len("tests."):].replace(".", "/") + ".py::" + name
    return f"{cls}::{name}"


def failure_text(case):
    for tag in ("failure", "error"):
        el = case.find(tag)
        if el is not None:
            return (el.get("message") or "") + "\n" + (el.text or "")
    return None


def first_dict(text):
    start = text.find("{")
    while start != -1:
        depth = 0
        for i in range(start, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        value = ast.literal_eval(text[start: i + 1])
                    except (ValueError, SyntaxError):
                        break
                    if isinstance(value, dict):
                        return value
                    break
        start = text.find("{", start + 1)
    return None


def figures(text):
    """(masked assertion, dB figures, dict figures) of a failure message; the assertion is its first line."""
    head = text.strip().splitlines()[0] if text.strip() else ""
    masked = NUMBER.sub("#", head)
    db = [float(x) for x in DB_FIGURE.findall(text.split("\n", 1)[0])]
    d = first_dict(text.split("\n", 1)[0]) or first_dict(text) or {}
    numeric = {k: v for k, v in d.items() if isinstance(v, (int, float)) and not isinstance(v, bool)}
    return masked, db, numeric


def parse_entries(path):
    entries, problems = {}, []
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^(.*?)\s+(owner-step|gate):\s*(.*)$", line)
        if not m:
            problems.append(f"{path}:{n}: neither owner-step nor gate: {line[:80]}")
            continue
        node, kind, rest = m.group(1), m.group(2), m.group(3)
        entries[node] = (kind, rest, n)
    return entries, problems


def steps_with_pass_row(log):
    done = set()
    if log.is_file():
        for line in log.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 4 and cells[1].startswith("S-") and cells[3] == "pass":
                done.add(cells[1])
    return done


def check_gate(node, rest, text, runner, root):
    m = re.match(r"^(GATE-[\w.-]+\.md)\s+os:\s*(\S+)\s+accepted:\s*(\{.*\})\s*$", rest)
    if not m:
        return "gate entry is malformed (GATE-x.md os: <runner|any> accepted: {json})"
    record, where, accepted_json = m.groups()
    rec = root / record
    if not rec.is_file():
        return f"gate record {record} does not exist"
    body = rec.read_text(encoding="utf-8")
    if not re.search(r"^- Status:\s*ANSWERED\b", body, re.M) or not re.search(r"^- Response:\s*accept-as-risk\b", body, re.M):
        return f"{record} is not ANSWERED with accept-as-risk"
    if where not in ("any", runner):
        return f"accepted only on {where}, failing on {runner}"
    try:
        accepted = json.loads(accepted_json)
    except json.JSONDecodeError as e:
        return f"accepted JSON does not parse: {e}"
    masked, db, d = figures(text)
    if not db and not d:
        return "the failure message has no figure to compare (a compile error, say), so it is never accepted"
    if masked != accepted.get("assertion"):
        return f"a different assertion fails now: {masked[:120]}"
    old_db = accepted.get("db", [])
    if len(old_db) != len(db):
        return "a different number of dB figures"
    for new, old in zip(db, old_db):
        if new > old + DB_TOLERANCE:
            return f"dB figure {new} is more than {DB_TOLERANCE} dB worse than the accepted {old}"
    old_d = accepted.get("dict", {})
    if "mean_us_per_sample" in old_d:
        new = d.get("mean_us_per_sample")
        if new is None or new > old_d["mean_us_per_sample"] * MEAN_FACTOR:
            return f"mean_us_per_sample {new} is more than 10 % above the accepted {old_d['mean_us_per_sample']}"
    if "over_half_fraction" in old_d:
        new = d.get("over_half_fraction")
        if new is None or new > old_d["over_half_fraction"] + OVER_HALF_TOLERANCE:
            return f"over_half_fraction {new} is worse than the accepted {old_d['over_half_fraction']} by more than {OVER_HALF_TOLERANCE}"
    return None


def main(argv):
    if len(argv) < 3:
        print("usage: check_allowed_red.py <junit.xml> [<junit-extra.xml>] <accepted_red.txt>", file=sys.stderr)
        return 2
    junit_files, accepted_path = [pathlib.Path(a) for a in argv[1:-1]], pathlib.Path(argv[-1])
    root = pathlib.Path.cwd()
    runner = os.environ.get("RUNNER_CLASS", "")
    problems = []
    entries, bad = parse_entries(accepted_path) if accepted_path.is_file() else ({}, [f"{accepted_path} is missing"])
    problems.extend(bad)
    extra_needed = pathlib.Path("tests_extra").is_dir() and any(pathlib.Path("tests_extra").glob("test_*.py"))
    cases = []
    for i, f in enumerate(junit_files):
        if not f.is_file():
            if i == 0 or extra_needed:
                problems.append(f"{f} is missing")
            continue
        cases.extend(ET.parse(f).getroot().iter("testcase"))
    done_steps = steps_with_pass_row(root / "EXECUTION_LOG.md")
    seen = set()
    for case in cases:
        node = node_id(case)
        text = failure_text(case)
        entry = entries.get(node)
        if text is None:
            if entry and entry[0] == "owner-step":
                problems.append(f"stale entry, the testcase passed: {node}")
            continue
        seen.add(node)
        if entry is None:
            problems.append(f"red and not accepted: {node}")
        elif entry[0] == "gate":
            why = check_gate(node, entry[1], text, runner, root)
            if why:
                problems.append(f"{node}: {why}")
    for node, (kind, rest, n) in entries.items():
        if kind == "owner-step":
            step = rest.split()[0] if rest.split() else ""
            if step in done_steps:
                problems.append(f"stale entry, {step} has a pass row in EXECUTION_LOG.md: {node}")
    for p in problems:
        print(f"check_allowed_red: {p}", file=sys.stderr)
    if not problems:
        print(f"allowed red ok: {len(seen)} red testcases, all accepted")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
