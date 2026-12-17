# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Stub of the `pd` command (plan/DECISIONS.md, Interfaces). Every subcommand reports 'not implemented' with exit 3,
so the frozen suite fails cleanly before implementation. Used only for red verification."""
import json, sys
json.dump({"error": "not implemented", "argv": sys.argv[1:]}, sys.stdout)
sys.exit(3)
