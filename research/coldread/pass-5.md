# Cold-read pass 5 (T3, fresh context, sonnet), 2026-12-10: last permitted pass (rigour standard, maximum 5)

3 items, amended after the pass:
1. Project reference graph (Core/Server/Cli cycle): fixed in S-003 action 1.
2. `.sh` files LF on the Windows runner: `*.sh text eol=lf` in S-001 action 5 with a Done-when check.
3. Template layout and `IPLUG2_DIR` for S-004/S-009/T-020/T-028: fixed in S-004 action 3.

The gate did not reach a pass with zero items within the 5 permitted passes. Under protocol 3.6 step 3 the three items are carried into Phase 4 as High risks R-001 to R-003 (mitigated by the amendments above, which no further independent cold read has checked), and the mechanical checks (scripts/cold_read_check.py) report zero items.
