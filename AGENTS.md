# WorldForge 3D Skills — Repository Engineering Guide

This repository hosts a modular, source-available 3D production skill suite and shared pure-Python kernel (`_core3d`) for AI coding agents across Claude Code, Codex, Antigravity, Cursor, and compatible hosts.

## Core Design Invariants

1. **Zero Personal Coupling in Tracked Files**
   - Never hardcode personal machine paths (`/Users/...`, private drive labels), personal accounts, credentials, API keys, or private third-party aggregators inside this repository.
   - User-specific provider plugins and machine preferences belong strictly outside git in `~/.config/worldforge-3d/` (overridable via `WORLDFORGE_CONFIG_DIR`).
   - Run `python3 -m unittest tests/test_public_hygiene.py` before any commit or release.

2. **Single Shared Kernel (`_core3d`)**
   - Keep shared Blender compatibility shims, storage watermarks, provider routing, physics invariants, and detached render supervision in `_core3d/`.
   - Outside Blender, `_core3d` MUST remain 100% Python standard library (Python 3.9+) with zero third-party pip requirements so it runs identically on host Python and Blender's embedded Python.
   - Skill scripts MUST be black-box CLI wrappers that support `--help` and print compact machine-readable JSON on the final output line.

3. **Skill Modularity & Size Discipline**
   - Keep all 8 skills in `skills/3d-*/SKILL.md` orthogonal, versionless in naming, and under 2,000 words each so agents can reload them cleanly after context compaction.
   - Never place nested `SKILL.md` files inside a skill directory (single-entry bundle exports convert member `SKILL.md` files into `modules/<name>/GUIDE.md`).

4. **Fail-Closed Verification & Zero Unapproved Spend**
   - Never trigger paid 3D generation APIs during automated tests or without explicit user cost confirmation at Gate 0.
   - Any Blender-side change MUST pass `tests/test_blender_live.py` against a real headless Blender binary when installed.
   - Any core or CLI change MUST pass `tests/test_core_offline.py`, `tests/test_bundle_and_cli.py`, and `tests/test_public_hygiene.py`.

## Common Verification Commands

```bash
# 1. Offline core + CLI + unified bundle + public hygiene tests ($0, no Blender needed)
python3 -m unittest discover -s tests -p "test_*.py" -v

# 2. Live headless Blender E2E tests (runs automatically in discover if Blender is found)
python3 -m unittest tests/test_blender_live.py -v

# 3. Inspect local environment and discovered providers ($0)
python3 -m _core3d.cli doctor
python3 -m _core3d.cli providers

# 4. Build self-contained single-entry unified skill bundle
python3 tools/build_unified_skill.py --out dist/worldforge-3d
```
