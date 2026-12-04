#!/usr/bin/env python3
"""Build a self-contained single-entry `worldforge-3d` family skill bundle.

Converts the 8 orthogonal skills under `skills/<name>/SKILL.md` into:
  <out>/
    SKILL.md                      # Single entry router (<= 1,500 words, zero nested SKILL.md)
    _core3d/                      # Self-contained shared Python kernel
    references/                   # Public pitfalls + plugin guide + profile template
    modules/<name>/GUIDE.md       # Member guides (renamed from SKILL.md to avoid nested-SKILL warnings)
    modules/<name>/scripts/       # Member CLI helpers

Usage:
  python3 tools/build_unified_skill.py --out dist/worldforge-3d
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]


def _extract_frontmatter_description(skill_md: Path) -> Tuple[str, str]:
    text = skill_md.read_text(encoding="utf-8")
    name = skill_md.parent.name
    desc = ""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if m:
        block = m.group(1)
        mn = re.search(r'^name:\s*["\']?([^"\'\n]+)["\']?', block, re.MULTILINE)
        md = re.search(r'^description:\s*["\']?(.*?)["\']?\s*$', block, re.MULTILINE)
        if mn:
            name = mn.group(1).strip()
        if md:
            desc = md.group(1).strip()
    return name, desc


def _ignore_junk(_src: str, names: List[str]) -> List[str]:
    return [n for n in names if n in ("__pycache__", ".DS_Store", ".pytest_cache") or n.endswith(".pyc")]


def build_bundle(out_dir: Path, clean: bool = True) -> Dict[str, object]:
    skills_dir = REPO_ROOT / "skills"
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
    if not skill_dirs:
        raise RuntimeError(f"No skills found under {skills_dir}")

    if out_dir.exists() and clean:
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Copy shared kernel, references, and license/notice files
    shutil.copytree(REPO_ROOT / "_core3d", out_dir / "_core3d", ignore=_ignore_junk, dirs_exist_ok=True)
    shutil.copytree(REPO_ROOT / "references", out_dir / "references", ignore=_ignore_junk, dirs_exist_ok=True)
    for legal_name in ("LICENSE", "NOTICE"):
        legal_src = REPO_ROOT / legal_name
        if legal_src.is_file():
            shutil.copy2(legal_src, out_dir / legal_name)

    rows: List[Tuple[str, str]] = []
    for sdir in skill_dirs:
        sname, sdesc = _extract_frontmatter_description(sdir / "SKILL.md")
        rows.append((sname, sdesc))
        mod_dest = out_dir / "modules" / sname
        mod_dest.mkdir(parents=True, exist_ok=True)
        # Rename SKILL.md -> GUIDE.md so multi-agent hosts never see nested SKILL.md files
        shutil.copy2(sdir / "SKILL.md", mod_dest / "GUIDE.md")
        scripts_src = sdir / "scripts"
        if scripts_src.is_dir():
            shutil.copytree(scripts_src, mod_dest / "scripts", ignore=_ignore_junk, dirs_exist_ok=True)

    table_lines = "\n".join(
        f"| `{name}` | {desc} | `modules/{name}/GUIDE.md` |" for name, desc in rows
    )
    router_md = f"""---
name: worldforge-3d
description: "Universal 3D production suite for Blender 4.2/5.x, Three.js Web3D, and Godot/Unity/Unreal: Gate 0 planning, SpatialIR city/world genesis, multi-provider asset forging (Poly Haven CC0, Hunyuan 3D, Tripo, Meshy, custom plugins), L00-L60 parallel assembly, fail-closed physics QA, and crash-safe rendering."
---

# WorldForge 3D (Unified Family Entry)

Use this suite for end-to-end 3D projects: real-world or stylized 3D city films, interactive Web3D/Three.js worlds, Godot/Unity/Unreal level packs, and hero 3D prop/character production.

## Mandatory Startup Sequence

1. **Always start with `modules/3d-director/GUIDE.md`**: run the zero-cost environment & provider doctor first:
   ```bash
   python3 modules/3d-director/scripts/doctor.py --live
   ```
2. **Lock Gate 0 (5 dimensions)** before any generation or scene building: subject & detail tier, target outputs, provider & spend cap, aspect/resolution/FPS, and physics preset (`realistic` / `scifi` / `game`).
3. **Never spend paid credits** without explicit user confirmation and passing the screen-space pixel budget gate (`python3 modules/3d-asset-forge/scripts/forge_probe.py --height-m ... --distance-m ...`).
4. **Private Local Overlay**: user-specific providers and machine storage preferences live outside the skill bundle in `~/.config/worldforge-3d/` and are discovered automatically.

## Module Routing Table

| Module | Purpose | Guide |
|---|---|---|
{table_lines}

## Shared References & Core CLI

- Technical pitfall catalog & automated checks: `references/pitfalls.md`
- Custom private provider plugin contract: `references/provider-plugin-guide.md`
- Core CLI (from this skill root): `python3 -m _core3d.cli doctor|providers|storage|budget|init-spec|smooth`
"""
    (out_dir / "SKILL.md").write_text(router_md, encoding="utf-8")

    # Safety assertion: verify zero nested SKILL.md files exist
    nested = [str(p.relative_to(out_dir)) for p in out_dir.rglob("SKILL.md") if p != out_dir / "SKILL.md"]
    if nested:
        raise RuntimeError(f"Nested SKILL.md detected in bundle: {nested}")

    return {
        "ok": True,
        "out_dir": str(out_dir),
        "module_count": len(rows),
        "modules": [r[0] for r in rows],
        "nested_skill_md": nested,
    }


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build single-entry worldforge-3d unified skill bundle")
    ap.add_argument("--out", default=str(REPO_ROOT / "dist" / "worldforge-3d"), help="Output bundle directory")
    ap.add_argument("--no-clean", action="store_true", help="Do not delete existing output directory first")
    args = ap.parse_args(argv)
    res = build_bundle(Path(args.out).expanduser(), clean=not args.no_clean)
    print(json.dumps(res, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
