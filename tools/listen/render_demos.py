#!/usr/bin/env python3
"""Demos for the listening gate (plan/PLAN.md S-LISTEN action 6): DI phrases rendered headlessly through the exported TS-9 and
Fuzz Face engines with the plug-in's 5 ms pot ramp and without the 200 ms fade-in (D-003; AA-51).

  python tools/listen/render_demos.py --di build/listen/di --events tools/listen/demos --out build/listen/demos \
      --work build/listen/work

Each tools/listen/demos/*.txt is one demo, <NN>-<topic>.txt -> demo-<NN>-<topic>.wav, one event per line (blank lines and
lines starting with # are ignored):
  phrase <name>                        the DI phrase to play (a file in --di, without .f64)
  circuit <ts9|fuzz_face>              the pedal
  jump <param> <value> <seconds>       set a control to <value> at <seconds>
  sweep <param> <from> <to> <start-seconds> <duration-seconds>
                                       move a control in a straight line; rendered as --param-at points every 10 ms
<param> is a parameter id of the export or a control's name (as `pd controls` names it). Values are wiper positions 0..1 for
pots and position indices for switches. Besides the files, one sweep demo per pot of each pedal is made from the manifest
(each pot swept 0 to 1 over the 4 s phrase, so that no pot is missed), numbered after the files.
Writes demos/LIST.md, one line per demo with its events.
"""
import argparse
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import listenlib as L  # noqa: E402

PEDALS = {"ts9": "DemoTsNine", "fuzz_face": "DemoFuzzFace"}
PHRASE_FOR_SWEEPS = "open-chord"
STEP_SECONDS = 0.010


def parse_events(text, where):
    demo = {"phrase": None, "circuit": None, "events": []}
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        word, args = parts[0], parts[1:]
        try:
            if word == "phrase" and len(args) == 1:
                demo["phrase"] = args[0]
            elif word == "circuit" and len(args) == 1 and args[0] in PEDALS:
                demo["circuit"] = args[0]
            elif word == "jump" and len(args) == 3:
                demo["events"].append(("jump", args[0], float(args[1]), float(args[2])))
            elif word == "sweep" and len(args) == 5:
                demo["events"].append(("sweep", args[0], float(args[1]), float(args[2]), float(args[3]), float(args[4])))
            else:
                raise ValueError("unknown or malformed event")
        except ValueError as ex:
            sys.exit(f"{where}:{number}: {ex}: '{line}'")
    if not demo["phrase"] or not demo["circuit"]:
        sys.exit(f"{where}: needs a phrase line and a circuit line")
    return demo


def resolve(param, manifest, where):
    names = [p["name"] for p in manifest["parameters"]]
    if param.isdigit() and int(param) < len(names):
        return int(param)
    if param in names:
        return names.index(param)
    sys.exit(f"{where}: no control '{param}' (the export has: {', '.join(names)})")


def param_arguments(demo, manifest, where):
    args = []
    for event in demo["events"]:
        pid = resolve(event[1], manifest, where)
        if event[0] == "jump":
            args += ["--param-at", f"{event[3]:.6g}:{pid}={event[2]:.6g}"]
        else:
            _, _, start_value, end_value, start, duration = event
            steps = max(1, int(round(duration / STEP_SECONDS)))
            for k in range(steps + 1):
                value = start_value + (end_value - start_value) * k / steps
                args += ["--param-at", f"{start + duration * k / steps:.6g}:{pid}={value:.6g}"]
    return args


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--di", required=True)
    ap.add_argument("--events", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", required=True)
    a = ap.parse_args(argv)
    di, events, out, work = (pathlib.Path(p) for p in (a.di, a.events, a.out, a.work))
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)

    demos = []  # (file stem, demo)
    files = sorted(events.glob("*.txt"))
    if not files:
        sys.exit(f"no event files in {events}")
    for f in files:
        demos.append((f"demo-{f.stem}", parse_events(f.read_text(encoding="utf-8"), str(f))))

    exports = {}

    def export_of(circuit):
        if circuit not in exports:
            folder = work / f"demo_export_{circuit}"
            manifest = L.emit(circuit, folder, PEDALS[circuit])
            exports[circuit] = (manifest, L.compile_harness(folder))
        return exports[circuit]

    # One sweep demo per pot of each pedal, numbered after the files.
    number = max([int(f.stem.split("-")[0]) for f in files if f.stem.split("-")[0].isdigit()] + [0])
    for circuit in PEDALS:
        manifest, _ = export_of(circuit)
        for p in manifest["parameters"]:
            if p["kind"] != "pot":
                continue
            number += 1
            slug = "".join(c if c.isalnum() else "-" for c in p["name"].lower())
            demos.append((f"demo-{number:02d}-sweep-{circuit}-{slug}", {
                "phrase": PHRASE_FOR_SWEEPS, "circuit": circuit,
                "events": [("sweep", str(p["id"]), 0.0, 1.0, 0.0, 4.0)]}))

    listing = ["# Demos", ""]
    for stem, demo in demos:
        manifest, exe = export_of(demo["circuit"])
        phrase_path = di / f"{demo['phrase']}.f64"
        if not phrase_path.exists():
            sys.exit(f"{stem}: no phrase {demo['phrase']} in {di}")
        extra = ["--ramp-ms", "5"] + param_arguments(demo, manifest, stem)
        y, report = L.render(exe, phrase_path, work / f"{stem}.f64", *extra)
        if report.get("recoveries", 0) != 0:
            sys.exit(f"{stem}: the engine recovered {report['recoveries']} time(s)")
        if not np.all(np.isfinite(y)):
            sys.exit(f"{stem}: non-finite output")
        peak = float(np.max(np.abs(y)))
        gain = 0.98 / peak if peak > 0.98 else 1.0  # a clip would be a defect of the file, not of the pedal
        L.write_wav(out / f"{stem}.wav", y * gain)
        what = ", ".join(" ".join(str(v) for v in e) for e in demo["events"]) or "no control moves"
        note = f" (scaled by {gain:.3f} to avoid clipping)" if gain != 1.0 else ""
        listing.append(f"- {stem}.wav: {demo['circuit']}, phrase {demo['phrase']}; {what}{note}")
        print(listing[-1], flush=True)
    (out / "LIST.md").write_text("\n".join(listing) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
