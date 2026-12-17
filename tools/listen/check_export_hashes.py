#!/usr/bin/env python3
"""S-INTEGRATE (PM5-13): the circuits of the listening evidence emit the same projects now as at the evidence commit.

  python tools/listen/check_export_hashes.py build/listen/METRICS.md

Reads the "Emitted projects" table of the evidence's METRICS.md, emits the four circuits again with tools/listen/hash_exports.py
and exits 1 if any hash differs (the evidence must then be rebuilt and questions 2 to 5 of G-LISTEN asked again), 0 if all four match.
"""
import pathlib
import re
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hash_exports as H  # noqa: E402
import listenlib as L  # noqa: E402


def recorded(path):
    rows = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(\w+)\s*\|\s*(\w+)\s*\|\s*([0-9a-f]{64})\s*\|$", line)
        if m:
            rows[m.group(1)] = (m.group(2), m.group(3))
    return rows


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    want = recorded(argv[0])
    if set(want) != set(H.NAMES):
        print(f"{argv[0]} holds hashes for {sorted(want)}, expected {sorted(H.NAMES)}", file=sys.stderr)
        return 1
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for circuit, name in H.NAMES.items():
            folder = pathlib.Path(tmp) / circuit
            L.emit(circuit, folder, name)
            now = H.project_hash(folder)
            same = now == want[circuit][1] and name == want[circuit][0]
            print(f"{circuit} {name}: {'same' if same else 'DIFFERENT'} (evidence {want[circuit][1][:12]}, now {now[:12]})")
            bad += not same
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
