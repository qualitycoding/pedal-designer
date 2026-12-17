#!/usr/bin/env python3
"""Turn the errors in a dotnet build log into GitHub annotations, so that a failed build can be read through the
check-run API (job logs need a login; annotations don't).

Usage: build_errors.py <log> <title>

It prints at most 40 distinct errors, each cut to 900 characters, and always exits 0: the build step that calls it
fails on its own account, with the exit code of dotnet.
"""
import re
import sys

MAX_ERRORS = 40
MAX_LENGTH = 900
ERROR = re.compile(r"(?:error|Error)\s+[A-Za-z]+\d+:|: error |npm ERR!|Unhandled exception|\bFAILED\b")


def clip(text: str) -> str:
    text = text.replace("%", "%25").replace("\r", "").replace("\n", "%0A")
    return text if len(text) <= MAX_LENGTH else text[: MAX_LENGTH - 3] + "..."


def main() -> int:
    log_path, title = sys.argv[1], sys.argv[2]
    with open(log_path, encoding="utf-8", errors="replace") as handle:
        lines = handle.read().splitlines()
    seen = []
    for line in lines:
        # MSBuild repeats each error in the summary; the file(line,col) prefix makes the repeats identical.
        text = line.strip()
        if ERROR.search(text) and text not in seen:
            seen.append(text)
    if not seen:
        tail = " // ".join(l.strip() for l in lines[-25:] if l.strip())
        print(f"::error title={title}::no error lines were found; the end of the log: {clip(tail)}")
        return 0
    for text in seen[:MAX_ERRORS]:
        print(f"::error title={title}::{clip(text)}")
    if len(seen) > MAX_ERRORS:
        print(f"::error title={title}::{len(seen) - MAX_ERRORS} more errors were not shown")
    return 0


if __name__ == "__main__":
    sys.exit(main())
