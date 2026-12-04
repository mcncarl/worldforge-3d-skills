@AGENTS.md

## Claude Code Notes

- Run skill helper scripts directly via Bash (`python3 skills/<skill>/scripts/<script>.py --help`) instead of reading full Python source into context unless debugging or editing `_core3d`.
- For multi-layer scene builds, assign each subagent a disjoint `L00`–`L60` namespace in `world_spec.json` and run `skills/3d-physics-qa/scripts/run_physics_gate.py` before final render or export.
