from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "minority-harness-engineering"
LINT = SKILL / "scripts" / "lint_portability.py"


class PortabilityTest(unittest.TestCase):
    def test_repository_passes(self) -> None:
        result = subprocess.run([sys.executable, str(LINT)], text=True, capture_output=True)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("passed", result.stdout)

    def test_platform_name_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "minority-harness-engineering"
            shutil.copytree(SKILL, copy)
            skill_file = copy / "SKILL.md"
            skill_file.write_text(skill_file.read_text() + "\n由 Codex 调用。\n", encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(copy / "scripts" / "lint_portability.py")],
                text=True,
                capture_output=True,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("platform name", result.stderr)

    def test_broken_relative_link_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "minority-harness-engineering"
            shutil.copytree(SKILL, copy)
            skill_file = copy / "SKILL.md"
            skill_file.write_text(
                skill_file.read_text() + "\n[missing](references/nope.md)\n", encoding="utf-8"
            )

            result = subprocess.run(
                [sys.executable, str(copy / "scripts" / "lint_portability.py")],
                text=True,
                capture_output=True,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("broken link", result.stderr)

    def test_missing_frontmatter_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "minority-harness-engineering"
            shutil.copytree(SKILL, copy)
            (copy / "SKILL.md").write_text("# no frontmatter\n", encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(copy / "scripts" / "lint_portability.py")],
                text=True,
                capture_output=True,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("frontmatter", result.stderr)


if __name__ == "__main__":
    unittest.main()
