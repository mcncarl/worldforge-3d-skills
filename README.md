# WorldForge 3D Skills

An extensible, fault-tolerant, source-available 3D production skill suite and shared Python kernel (`_core3d`) for AI coding agents.

Built for four major 3D production targets:
1. **Cinema & Architectural Worlds** — kilometer-scale real-world cities (OSM/DEM) or sci-fi/stylized worlds rendered in Blender 4.2–5.x with C2 smooth cameras, beat-synced audio, and chunked crash-safe rendering.
2. **Interactive Web3D & Games** — Three.js / WebGPU viewers, strict glTF budget optimization, and headless browser WebGL QA.
3. **Game Engine Asset Packs** — Godot 4, Unity, and Unreal ready GLB exports with collision meshes, welded LODs, and verified round-trip integrity.
4. **Hero Props & Commercial Visuals** — screen-space pixel budget gating, multi-provider AI 3D routing, and studio turnaround QA.

---

## Architecture

```text
worldforge-3d-skills/
├── _core3d/              # Pure-stdlib shared kernel + Blender 4.2/5.x compat & QA modules
│   └── providers/        # Capability-based router + built-in universal providers + external plugin loader
├── skills/               # 8 orthogonal standard Agent Skills (each <= 2,000 words)
│   ├── 3d-director/      # Gate 0 contract, environment doctor, 3-stage director gates
│   ├── 3d-world-genesis/ # SpatialIR terrain/water/road/parcel compiler
│   ├── 3d-asset-forge/   # Pixel budget lock, multi-provider routing, Blender normalization
│   ├── 3d-scene-assembly/# L00-L60 namespace isolation + native keyframe baking
│   ├── 3d-physics-qa/    # Fail-closed BVH grounding/clearance + quaternion & GLB round-trip gate
│   ├── 3d-target-cinema/ # Smooth camera QA, detached chunked render, EXR & 3-pack MP4
│   ├── 3d-target-webgame/# Three.js / WebGPU scaffolding + draw-call WebGL QA
│   └── 3d-target-engine/ # Godot / Unity / Unreal export presets
├── references/           # Public technical pitfalls catalog & external provider plugin guide
├── tools/                # Single-entry unified bundle exporter (`build_unified_skill.py`)
└── tests/                # Offline unit tests, live headless Blender tests, public hygiene gate
```

## Zero-Key Quickstart ($0 Out of the Box)

Every user can run a full environment check and zero-cost Poly Haven CC0 + Blender Procedural workflow immediately without signing up for any paid API:

```bash
# Check local hardware, Blender version, storage watermarks, and available providers
python3 -m _core3d.cli doctor

# List active providers & zero-cost capability routing
python3 -m _core3d.cli providers

# Run full offline + live headless Blender test suite
python3 -m unittest discover -s tests -p "test_*.py" -v
```

## Built-in Universal Providers & Private Local Plugins

The public repository ships only universal, open-ecosystem providers:
- **Zero-Key Free**: `polyhaven` (CC0 HDRIs, PBR textures, 3D props), `procedural` (offline Blender BMesh / Geometry Nodes)
- **Official Bring-Your-Own-Key / Web Handoff**: `hunyuan3d` (Tencent Cloud official API with built-in 1–3 concurrency queue + Web portal guide), `tripo_official`, `meshy_official`, `scenario_mcp` (optional), `local_oss` (self-hosted ComfyUI / Hunyuan3D-2 / TRELLIS)

Need to connect a personal aggregator CLI, corporate gateway, or custom GPU cluster without modifying this repository? Drop a Python plugin into:

```text
~/.config/worldforge-3d/
├── profile.json           # Your default provider priority, external storage root, and style defaults
└── providers.d/
    └── my_provider.py     # Auto-discovered ProviderAdapter plugin (never committed to git)
```

See [references/provider-plugin-guide.md](references/provider-plugin-guide.md) for the exact plugin contract.

## Installation for AI Agents

- **One-command install via `npx skills`**:
  ```bash
  npx skills add mcncarl/worldforge-3d-skills
  ```
- **Multi-skill manual install (standard)**: clone and link the 8 folders under `skills/` into your agent host (`~/.agents/skills/`, `.claude/skills/`, `.codex/skills/`, etc.).
- **Single-entry unified family skill**: build one self-contained `worldforge-3d` skill (converting member `SKILL.md` files into `modules/<name>/GUIDE.md` with zero nested `SKILL.md` conflicts):

```bash
git clone https://github.com/mcncarl/worldforge-3d-skills.git
cd worldforge-3d-skills
python3 tools/build_unified_skill.py --out /tmp/worldforge-3d
```

> **中文简介**：`worldforge-3d-skills` 是一套面向 AI Coding Agent（Claude Code / Codex / Antigravity / Cursor 等）的高扩展、高容错、源码公开通用 3D 创作 Skill 套件与纯标准库 Python 内核，覆盖影视级 3D 城市场景、Web3D（Three.js / WebGPU）交互展示、Godot / Unity / Unreal 引擎资产导出与单体主角制作。克隆即享 **零费用、零 Key**（Poly Haven CC0 + Blender 本地程序化）开箱体验，并支持按需配置腾讯混元 3D / Tripo / Meshy / Scenario / 本地开源模型或通过 `~/.config/worldforge-3d/providers.d/` 挂接自定义私有 Provider 插件。

## License & Commercial Licensing / 许可证与商业授权

- **Noncommercial Use (Free)**: Licensed under the **[PolyForm Noncommercial License 1.0.0](LICENSE)** (`PolyForm-Noncommercial-1.0.0`). Personal study, hobby projects, research, and noncommercial organizations may use, modify, and share freely with the required attribution in [NOTICE](NOTICE).
- **Commercial Use (Authorization Required)**: Any commercial use — including paid products, client/agency production, commercial SaaS, reselling, or internal corporate production — **requires a separate commercial license**.
- **中文说明**：本仓库采用 **PolyForm Noncommercial 1.0.0** 协议公开源码。**个人学习、研究、非商业项目可免费使用并须保留 [NOTICE](NOTICE) 署名；任何商业用途（含商单制作、企业内部生产、付费产品/SaaS 集成或二次售卖）须提前取得作者书面商业授权。**
- **Commercial Inquiries / 商业授权联系**：
  - Website / 官网：[https://yichen.ai](https://yichen.ai)
  - GitHub：[https://github.com/mcncarl/worldforge-3d-skills](https://github.com/mcncarl/worldforge-3d-skills)
