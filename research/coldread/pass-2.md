# Cold-read pass 2 (T3 dry run, fresh context, sonnet), 2026-12-10

14 items; all resolved by amendment. One reported fact was wrong and needed no change: SP04 is on the branch (research/spikes/sp04-bundle-check). Per-runner notes for amended commands: PD_CLI `dotnet artifacts/pd/pd.dll` (Linux: resolved by `shutil.which` to /usr/bin/dotnet or the setup-dotnet path; Windows: `dotnet` resolves to `C:\Program Files\dotnet\dotnet.exe`, split with posix=False is a single token); `TESTS=...` guard is bash on both; deps job Linux only.

Items: 1 Windows PD_CLI; 2 JUnit id rule; 3 tests_extra guard and imports; 4 API rate limit polling; 5 unknown-type rule in the pre-pass; 6 deps job commands; 7 non-halting freeze request; 8 skills repo probe; 9 METRICS miss route; 10 merge conflict handling; 11 export build generators, bundle search, cache; 12 dispatcher registration; 13 settings folder; 14 S-UI typo, bench stub, S-INTEGRATE checkpoint.
