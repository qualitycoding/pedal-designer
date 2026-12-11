#!/usr/bin/env python3
"""Print the last lines of a log as GitHub error annotations, so that a failed step can be read through the check-run
API (job logs need a login). Usage: annotate_tail.py <log> <title> [<lines>]. Always exits 0: the step that calls it
fails on its own account."""
import sys

LIMIT = 900


def clip(text):
    text = text.replace("%", "%25").replace("\r", "").replace("\n", "%0A")
    return text if len(text) <= LIMIT else text[: LIMIT - 3] + "..."


def main():
    path, title = sys.argv[1], sys.argv[2]
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    with open(path, encoding="utf-8", errors="replace") as handle:
        lines = [l.rstrip() for l in handle.read().splitlines() if l.strip()]
    tail = lines[-count:]
    # five lines to an annotation keeps the number of annotations small and the order readable
    for i in range(0, len(tail), 5):
        print(f"::error title={title} ({i // 5 + 1})::{clip(chr(10).join(tail[i:i + 5]))}")
    print(f"::error title={title}::{len(lines)} lines in the log; the last {len(tail)} are shown")
    return 0


if __name__ == "__main__":
    sys.exit(main())
