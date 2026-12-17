#!/usr/bin/env python3
"""Per pair, the figures tests/test_listen_bundle.py (T-070) judges, printed so that one run shows all twelve and not only the first
failure. Never fails; T-070 is the check. The frozen test's own functions are used, unchanged.

  python tools/listen/pair_fit_report.py --bundle B --sources ref --cands cand
"""
import argparse
import base64
import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]


def load_test_module():
    spec = importlib.util.spec_from_file_location("frozen_listen_bundle", ROOT / "tests" / "test_listen_bundle.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--sources", required=True)
    ap.add_argument("--cands", required=True)
    a = ap.parse_args(argv)
    t = load_test_module()
    b, s, c = (pathlib.Path(p) for p in (a.bundle, a.sources, a.cands))
    key = json.loads(base64.b64decode((b / "key.json.b64").read_text().strip()))
    stems = json.loads(base64.b64decode((b / "sources.json.b64").read_text().strip()))
    print("| pair | stem | stem gap (dB) | clip vs reference stem (dB) | clip vs candidate stem (dB) | margin (dB) | T-070 |")
    print("|---|---|---|---|---|---|---|")
    for name in sorted(key):
        clip, _ = t.read_wav(b / f"{name}-{key[name]}.wav")
        src, _ = t.read_wav(s / f"{stems[name]}.wav")
        cand, _ = t.read_wav(c / f"{stems[name]}.wav")
        gap = t.fit_residual_db(cand[:len(src)], src)
        to_ref, to_cand = t.fit_residual_db(clip, src), t.fit_residual_db(clip, cand)
        if gap <= -115.0:
            verdict = "skipped (stems identical at 24 bits)"
        else:
            verdict = "ok" if to_ref <= -110.0 and to_cand - to_ref >= 6.0 else "FAIL"
        print(f"| {name} | {stems[name]} | {gap:.1f} | {to_ref:.1f} | {to_cand:.1f} | {to_cand - to_ref:.1f} | {verdict} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
