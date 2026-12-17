#!/usr/bin/env python3
"""Candidate renders for the listening test, and the check that precedes the pairs (plan/PLAN.md S-LISTEN actions 2 and 3).

  python tools/listen/make_listen_cands.py --di build/listen/di --ref build/listen/ref --out build/listen/cand \
      --work build/listen/work --metrics build/listen/METRICS.md

For the clipper and rc2 circuits: `pd export emit`, compile pd_engine_render against the emitted engine, render each DI
phrase (float64 in, float64 out, default controls, no fade) and write <circuit>-<phrase>.wav (24-bit, 48 kHz). Then, per stem,
the rms error of the candidate against the reference in dB and the fraction of Newton-capped steps (--report-capped), written as
a table to METRICS.md. A stem above -80 dB (the frozen threshold of T-010, T-011 and T-023) makes the script exit 3 after
writing the table: it is the failure that halts at G-005. A stem the owner has accepted (ci/listen_accepted.txt, with its risk id
and gate record) is marked as accepted in the table and does not fail; a listed stem that is within the limit fails as stale.
"""
import argparse
import pathlib
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import listenlib as L  # noqa: E402

CIRCUITS = {"clipper": "ListenClipper", "rc2": "ListenRcTwo"}
LIMIT_DB = -80.0
ACCEPTED_FILE = pathlib.Path(__file__).resolve().parents[2] / "ci" / "listen_accepted.txt"


def read_accepted(path=ACCEPTED_FILE):
    """{stem: risk id} from ci/listen_accepted.txt (lines: stem, risk id, gate record; '#' starts a comment)."""
    accepted = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            parts = line.split()
            if len(parts) != 3:
                sys.exit(f"{path}: expected '<stem> <risk id> <gate record>', got {line!r}")
            accepted[parts[0]] = parts[1]
    return accepted


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--di", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--metrics", required=True)
    a = ap.parse_args(argv)
    di, ref, out, work = (pathlib.Path(p) for p in (a.di, a.ref, a.out, a.work))
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    rows = []
    for circuit, name in CIRCUITS.items():
        folder = work / f"export_{circuit}"
        if not folder.exists():
            L.emit(circuit, folder, name)
        exe = L.compile_harness(folder)
        for phrase_file in sorted(di.glob("*.f64")):
            phrase = phrase_file.stem
            stem = f"{circuit}-{phrase}"
            reference_path = ref / f"{stem}.wav"
            if not reference_path.exists():
                sys.exit(f"missing reference {reference_path}")
            y, report = L.render(exe, phrase_file, work / f"{stem}.f64", "--report-capped")
            if report.get("recoveries", 0) != 0:
                sys.exit(f"{stem}: the engine recovered {report['recoveries']} time(s)")
            r, fs = sf.read(str(reference_path))
            if fs != L.FS or len(r) != len(y):
                sys.exit(f"{stem}: reference has {len(r)} samples at {fs} Hz, candidate {len(y)} at {L.FS}")
            err = L.rms_error_db(y, r)
            capped = report.get("capped_steps", 0) / (len(y) * L.OVERSAMPLE)
            L.write_wav(out / f"{stem}.wav", y)
            rows.append((stem, err, capped))
            print(f"{stem}: {err:.1f} dB, capped {100 * capped:.4f} %", flush=True)
    accepted = read_accepted()
    stale = [s for s, e, _ in rows if s in accepted and e <= LIMIT_DB]
    unknown = [s for s in accepted if s not in {r[0] for r in rows}]
    worst = max(e for _, e, _ in rows)
    lines = ["# Listening candidates against their references", "",
             "rms error of the exported engine's render against the ngspice reference (frozen limit: at most -80 dB), and the fraction of",
             "Newton steps that hit the iteration cap (the engine's own report, --report-capped).", "",
             "| stem | rms error (dB) | capped steps (%) | within -80 dB |", "|------|----------------|------------------|---------------|"]
    for stem, err, capped in rows:
        verdict = "yes" if err <= LIMIT_DB else (f"NO, accepted ({accepted[stem]})" if stem in accepted else "NO")
        lines.append(f"| {stem} | {err:.1f} | {100 * capped:.4f} | {verdict} |")
    lines += ["", f"Worst stem: {worst:.1f} dB."]
    pathlib.Path(a.metrics).write_text("\n".join(lines) + "\n", encoding="utf-8")
    if stale or unknown:
        print(f"ci/listen_accepted.txt is stale: within the limit {stale}, not a stem {unknown}", file=sys.stderr)
        return 3
    over = [s for s, e, _ in rows if e > LIMIT_DB and s not in accepted]
    if over:
        print(f"a stem is above {LIMIT_DB} dB and not accepted: {over}; see {a.metrics}", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
