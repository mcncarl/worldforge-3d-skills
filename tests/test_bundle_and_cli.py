"""CLI & self-contained single-entry unified bundle tests ($0)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


class CLIAndBundleTests(unittest.TestCase):
    def _clean_env(self, cfg_dir: str) -> dict:
        env = dict(os.environ)
        env["WORLDFORGE_CONFIG_DIR"] = cfg_dir
        env.pop("WORLDFORGE_STORAGE_ROOT", None)
        env.pop("WORLDFORGE_PROVIDER_DIRS", None)
        env.pop("WORLDFORGE_ROOT", None)
        return env

    def test_core_cli_commands_isolated(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            env = self._clean_env(td)
            p_doc = subprocess.run(
                [sys.executable, "-m", "_core3d.cli", "doctor"],
                cwd=str(REPO_ROOT),
                env=env,
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual(p_doc.returncode, 0, p_doc.stderr)
            doc = json.loads(p_doc.stdout)
            self.assertIn("polyhaven", doc["ready_providers"])

            p_bg = subprocess.run(
                [sys.executable, "-m", "_core3d.cli", "budget", "--height-m", "1.7", "--distance-m", "90"],
                cwd=str(REPO_ROOT),
                env=env,
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(p_bg.returncode, 0, p_bg.stderr)
            bg = json.loads(p_bg.stdout)
            self.assertFalse(bg["allow_paid_ai"])

            spec_out = Path(td) / "world_spec.json"
            p_sp = subprocess.run(
                [sys.executable, "-m", "_core3d.cli", "init-spec", "--project-id", "t1", "--out", str(spec_out)],
                cwd=str(REPO_ROOT),
                env=env,
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(p_sp.returncode, 0, p_sp.stderr)
            self.assertTrue(spec_out.is_file())

    def test_unified_bundle_self_contained_and_zero_nested_skill_md(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bundle_dir = Path(td) / "worldforge-3d"
            cfg_dir = Path(td) / "empty_cfg"
            cfg_dir.mkdir()
            env = self._clean_env(str(cfg_dir))

            p_build = subprocess.run(
                [sys.executable, str(REPO_ROOT / "tools/build_unified_skill.py"), "--out", str(bundle_dir)],
                cwd=str(REPO_ROOT),
                env=env,
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual(p_build.returncode, 0, p_build.stderr)
            meta = json.loads(p_build.stdout)
            self.assertEqual(meta["module_count"], 8)
            self.assertEqual(meta["nested_skill_md"], [])

            # Verify literally only 1 SKILL.md exists in the entire bundle
            all_skill_mds = list(bundle_dir.rglob("SKILL.md"))
            self.assertEqual(all_skill_mds, [bundle_dir / "SKILL.md"])

            # Run bundled scripts from outside REPO_ROOT to prove self-contained _core3d resolution
            p_doc = subprocess.run(
                [sys.executable, str(bundle_dir / "modules/3d-director/scripts/doctor.py")],
                cwd=td,
                env=env,
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual(p_doc.returncode, 0, p_doc.stderr)
            self.assertIn("polyhaven", json.loads(p_doc.stdout)["ready_providers"])

            # Test web viewer scaffolder inside bundle
            html_out = Path(td) / "web" / "index.html"
            p_web = subprocess.run(
                [
                    sys.executable,
                    str(bundle_dir / "modules/3d-target-webgame/scripts/scaffold_web_viewer.py"),
                    "--glb",
                    "./scene.glb",
                    "--out",
                    str(html_out),
                ],
                cwd=td,
                env=env,
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(p_web.returncode, 0, p_web.stderr)
            self.assertIn("__WF3D_REPORT", html_out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
