#!/usr/bin/env python3
"""Fail unless a JUnit XML file exists and reports at least one test case (skill ci-gate-must-be-able-to-fail, rule 8).

Usage: assert_tests_ran.py <junit.xml>
Prints the testcase count. Exit 0 when the count is above zero, 1 otherwise (missing file, unparsable file or no tests).
"""
import pathlib
import sys
import xml.etree.ElementTree as ET


def count_testcases(path):
    root = ET.parse(path).getroot()
    return sum(1 for _ in root.iter("testcase"))


def main(argv):
    if len(argv) != 2:
        print("usage: assert_tests_ran.py <junit.xml>", file=sys.stderr)
        return 2
    path = pathlib.Path(argv[1])
    if not path.is_file():
        print(f"assert_tests_ran: {path} is missing", file=sys.stderr)
        return 1
    try:
        n = count_testcases(path)
    except ET.ParseError as e:
        print(f"assert_tests_ran: {path} does not parse: {e}", file=sys.stderr)
        return 1
    print(f"testcases: {n}")
    if n == 0:
        print(f"assert_tests_ran: {path} reports zero tests", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
