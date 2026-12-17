#!/usr/bin/env python3
"""The hash of each emitted project the listening evidence rests on (plan/PLAN.md S-INTEGRATE, PM5-13).

  python tools/listen/hash_exports.py [--markdown]

Emits the four circuits of the evidence (clipper and rc2 for the pairs, ts9 and fuzz_face for the demos), with the names the
listening scripts use, into a temporary folder, and prints for each the sha256 over its sorted file list and contents. With
--markdown the output is a table for METRICS.md. build_all.sh appends it to METRICS.md at the evidence commit; S-INTEGRATE runs
it again at HEAD and compares: a different hash means the evidence must be rebuilt.
"""
import argparse
import hashlib
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import listenlib as L  # noqa: E402

NAMES = {"clipper": "ListenClipper", "rc2": "ListenRcTwo", "ts9": "DemoTsNine", "fuzz_face": "DemoFuzzFace"}


def project_hash(folder):
    folder = pathlib.Path(folder)
    digest = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        data = path.read_bytes()
        digest.update(path.relative_to(folder).as_posix().encode("utf-8"))
        digest.update(b"\0" + str(len(data)).encode("ascii") + b"\0")
        digest.update(data)
    return digest.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--markdown", action="store_true")
    a = ap.parse_args(argv)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for circuit, name in NAMES.items():
            folder = pathlib.Path(tmp) / circuit
            L.emit(circuit, folder, name)
            rows.append((circuit, name, project_hash(folder)))
    if a.markdown:
        print("\n## Emitted projects\n\nsha256 over each emitted project's sorted file list and contents (tools/listen/hash_exports.py):\n")
        print("| circuit | name | sha256 |\n|---------|------|--------|")
        for circuit, name, h in rows:
            print(f"| {circuit} | {name} | {h} |")
    else:
        for circuit, name, h in rows:
            print(f"{circuit} {name} {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
