"""Strict public open-source hygiene & skill metadata gate.

Ensures zero hardcoded personal machine paths, drive labels, credentials, private emails,
oversized SKILL.md files (>2,000 words), or nested SKILL.md violations enter the public repository.
Pass comma-separated extra local terms via `WORLDFORGE_FORBIDDEN_TERMS` for local pre-release checks.
"""
from __future__ import annotations

import json
import os
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "dist", "build", "work", "node_modules"}
TEXT_SUFFIXES = {".py", ".md", ".json", ".toml", ".txt", ".sh", ".yml", ".yaml", ".js", ".html", ""}

SECRET_AND_PATH_PATTERNS = [
    ("hardcoded_macos_user_path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
    ("hardcoded_windows_user_path", re.compile(r"[A-Za-z]:\\\\Users\\\\[A-Za-z0-9._-]+\\\\")),
    ("non_ascii_volume_label", re.compile(r"/Volumes/[^\x00-\x7F]+")),
    ("openai_or_api_secret_key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("tencent_akid_secret", re.compile(r"\bAKID[A-Za-z0-9]{20,}\b")),
    ("github_pat_token", re.compile(r"\bghp_[A-Za-z0-9]{20,}\b")),
    ("personal_email", re.compile(r"[A-Za-z0-9._%+-]+@(?:gmail|qq|163|icloud|outlook)\.com\b", re.IGNORECASE)),
]


def _iter_repo_files() -> list[Path]:
    files: list[Path] = []
    for root, dirs, filenames in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fname in filenames:
            p = Path(root) / fname
            if p.suffix.lower() in TEXT_SUFFIXES:
                files.append(p)
    return sorted(files)


class PublicHygieneTests(unittest.TestCase):
    def test_zero_secrets_personal_paths_or_forbidden_terms(self) -> None:
        extra_terms = [
            t.strip() for t in os.environ.get("WORLDFORGE_FORBIDDEN_TERMS", "").split(",") if t.strip()
        ]
        violations: list[str] = []

        for path in _iter_repo_files():
            rel = str(path.relative_to(REPO_ROOT))
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for rule_name, regex in SECRET_AND_PATH_PATTERNS:
                if rel == "tests/test_public_hygiene.py":
                    continue
                for m in regex.finditer(content):
                    violations.append(f"{rel}: matched {rule_name} ({m.group(0)!r})")
            for term in extra_terms:
                if term.lower() in content.lower():
                    violations.append(f"{rel}: contains forbidden local term {term!r}")

        self.assertEqual(violations, [], "Public hygiene violations detected:\n" + "\n".join(violations))

    def test_skills_manifest_and_word_budget(self) -> None:
        manifest = json.loads((REPO_ROOT / "skills.json").read_text(encoding="utf-8"))
        plugin = json.loads((REPO_ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["skills"]), 8)
        self.assertEqual(len(plugin["skills"]), 8)

        for entry in manifest["skills"]:
            sdir = REPO_ROOT / entry["path"]
            skill_md = sdir / "SKILL.md"
            self.assertTrue(skill_md.is_file(), f"Missing {skill_md}")
            text = skill_md.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), f"Missing frontmatter in {skill_md}")
            self.assertIn(f"name: {entry['name']}", text)
            word_count = len(text.split())
            self.assertLessEqual(word_count, 2000, f"{skill_md} exceeds 2,000-word budget ({word_count})")
            nested = [p for p in sdir.rglob("SKILL.md") if p != skill_md]
            self.assertEqual(nested, [], f"Nested SKILL.md inside {sdir}: {nested}")


if __name__ == "__main__":
    unittest.main()
