#!/usr/bin/env python3
"""Writes docs/perf/BASELINE.md from the bench annotations of a CI run (plan/PLAN.md S-011 action 2, PM-26): the figures are read from
the `bench` and `bench-big-muff` notices of the check runs of one commit, through the unauthenticated GitHub API, never typed by hand.

Usage: write_baseline.py <head-sha> [output]   (default output: docs/perf/BASELINE.md)
"""
import json
import pathlib
import re
import sys
import urllib.request

REPO = "qualitycoding/pedal-designer"
BUDGET = 5.208


def get(url):
    with urllib.request.urlopen(url) as response:
        return json.load(response)


def notices(sha):
    found = {}
    for run in get(f"https://api.github.com/repos/{REPO}/commits/{sha}/check-runs")["check_runs"]:
        for a in get(f"https://api.github.com/repos/{REPO}/check-runs/{run['id']}/annotations?per_page=100"):
            title, message = str(a.get("title")), a.get("message") or ""
            if title == "bench":
                found.setdefault("bench", []).append(message)
            elif title == "bench-big-muff":
                found.setdefault("big", []).append(message)
    return found


def field(message, name):
    match = re.search(rf"{name}=(\S+)", message)
    return match.group(1) if match else ""


def json_after(message, key):
    match = re.search(rf"{key}=(\{{.*?\}})(?:\s|$)", message)
    return json.loads(match.group(1)) if match else None


def main():
    sha = sys.argv[1]
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "docs/perf/BASELINE.md")
    found = notices(sha)
    if not found.get("bench"):
        sys.exit(f"no `bench` notice on the check runs of {sha}")
    lines = [
        "# Performance baseline",
        "",
        f"Written by `scripts/write_baseline.py` from the `bench` and `bench-big-muff` annotations of the CI run at commit `{sha}`; nothing here is typed by hand.",
        f"Fuzz Face (`tests/fixtures/circuits/fuzz_face.schx`), 10 s, block 128, pots swept as a 0.5 Hz triangle, first second not measured. Budget (A-016, a quarter of one core at 48 kHz): {BUDGET} us per sample, `over_half_fraction` at most 0.001.",
        "",
        "| Runner | Engine | mean us per sample | over_half_fraction | max_block_fraction | blocks measured | capped_steps |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for message in sorted(found["bench"]):
        runner = field(message, "runner")
        for engine, key in (("C# (SchematicProcessor)", "csharp"), ("C++ (exported engine)", "cpp")):
            data = json_after(message, key)
            if data:
                lines.append(f"| {runner} | {engine} | {data['mean_us_per_sample']:.4f} | {data['over_half_fraction']:.6f} | {data['max_block_fraction']:.4f} | {data['blocks']} | {data.get('capped_steps', '')} |")
    if found.get("big"):
        lines += ["", "Informational, no threshold (PM-15): LiveSPICE's Big Muff Pi (`tools/bench/big_muff.schx`), same settings, C# engine.", "",
                  "| Runner | mean us per sample | over_half_fraction | max_block_fraction |", "| --- | --- | --- | --- |"]
        for message in sorted(found["big"]):
            data = json.loads(re.search(r"(\{.*\})", message).group(1))
            lines.append(f"| {field(message, 'runner')} | {data['mean_us_per_sample']:.4f} | {data['over_half_fraction']:.4f} | {data['max_block_fraction']:.4f} |")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}")


main()
