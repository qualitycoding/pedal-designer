---
id: K-20261216T231600Z-cpp-clamp-with-less-than-comparisons-passes-nan
statement: "In C++ a clamp written `v < 0 ? 0 : (v > 1 ? 1 : v)` returns NaN for a NaN input, because both comparisons are false; `v >= 0 ? (v > 1 ? 1 : v) : 0` returns 0 for NaN."
status: current
supersedes: []
tags: [subject:cpp-floating-point, tech:validation, phase:adversarial]
applies_to_version: "ISO C++17, g++ 13.3"
source: { url: "", doi: "", title: "tests_extra/cpp/pd_dsp_tests.cpp mode hostile, run against the plug-in DSP before and after the fix", locator: "failure message: host value nan for parameter 0 made the engine recover 12 time(s)", accessed: "2026-12-16", tier: 3 }
confidence: single-source
derived_from: []
discovered_by: implementer
run: impl-20261210T175941Z-pedal-designer
recorded_at: 2026-12-16T23:16:00Z
---
Observed with g++ 13.3 at -O1 on the stand-in engine. The IEEE 754 rule (every ordered comparison with NaN is false) makes it hold for any conforming compiler without -ffast-math.
