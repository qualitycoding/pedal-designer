# Performance baseline

Written by `scripts/write_baseline.py` from the `bench` and `bench-big-muff` annotations of the CI run at commit `4a246ee13f4b191d039acd02735856b11d50c0f9`; nothing here is typed by hand.
Fuzz Face (`tests/fixtures/circuits/fuzz_face.schx`), 10 s, block 128, pots swept as a 0.5 Hz triangle, first second not measured. Budget (A-016, a quarter of one core at 48 kHz): 5.208 us per sample, `over_half_fraction` at most 0.001.

| Runner | Engine | mean us per sample | over_half_fraction | max_block_fraction | blocks measured | capped_steps |
| --- | --- | --- | --- | --- | --- | --- |
| ubuntu-24.04 | C# (SchematicProcessor) | 1.7874 | 0.000000 | 0.1337 | 3375 | 1735 |
| ubuntu-24.04 | C++ (exported engine) | 1.1615 | 0.000000 | 0.0774 | 3375 |  |
| windows-2022 | C# (SchematicProcessor) | 2.1620 | 0.000000 | 0.2706 | 3375 | 1735 |
| windows-2022 | C++ (exported engine) | 1.2962 | 0.000000 | 0.1291 | 3375 |  |

Informational, no threshold (PM-15): LiveSPICE's Big Muff Pi (`tools/bench/big_muff.schx`), same settings, C# engine.

| Runner | mean us per sample | over_half_fraction | max_block_fraction |
| --- | --- | --- | --- |
| ubuntu-24.04 | 16.8031 | 1.0000 | 1.1195 |
| windows-2022 | 24.9232 | 1.0000 | 1.8811 |
