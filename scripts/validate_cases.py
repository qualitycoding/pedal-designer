#!/usr/bin/env python3
"""Print the names of the circuits that SpiceForge.Validate's `dynamic` output reports as not passing.

Usage: validate_cases.py <validate-output.txt>
The output has one block per circuit, opened by a line "=== <name>". A block fails when it holds an "error:" line or a
status of CHECK, FAIL or NOT FINITE. One name per line, in order, without duplicates.
"""
import re
import sys

BAD = re.compile(r"^\s*error:|\b(CHECK|FAIL|NOT FINITE)\b")


def failing(text):
    names, current, seen = [], None, set()
    for line in text.splitlines():
        if line.startswith("=== "):
            current = line[4:].strip()
        elif current and BAD.search(line) and current not in seen:
            seen.add(current)
            names.append(current)
    return names


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: validate_cases.py <validate-output.txt>", file=sys.stderr)
        sys.exit(2)
    with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
        for name in failing(f.read()):
            print(name)
