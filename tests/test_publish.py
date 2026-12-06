from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "minority-harness-engineering"
VERIFY = SKILL / "scripts" / "verify_publish.py"


def run_verify(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(VERIFY), "--root", str(root)],
        text=True,
        capture_output=True,
    )


class PublishTest(unittest.TestCase):
    def test_repository_passes(self) -> None:
        result = run_verify(REPO)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("publish check passed", result.stdout)

    def test_duplicate_skill_file_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture(Path(directory))
            extra = root / "skills" / "other" / "SKILL.md"
            extra.parent.mkdir(parents=True)
            extra.write_text(
                "---\nname: other\ndescription: duplicate\n---\n\n# Other\n",
                encoding="utf-8",
            )

            result = run_verify(root)

            self.assertEqual(result.returncode, 1)
            self.assertIn("expected exactly one SKILL.md", result.stderr)

    def test_missing_description_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture(Path(directory))
            skill_file = root / "skills" / "minority-harness-engineering" / "SKILL.md"
            lines = [
                line
                for line in skill_file.read_text(encoding="utf-8").splitlines()
                if not line.startswith("description:")
            ]
            skill_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

            result = run_verify(root)

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing frontmatter field: description", result.stderr)

    def test_broken_link_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture(Path(directory))
            skill_file = root / "skills" / "minority-harness-engineering" / "SKILL.md"
            skill_file.write_text(
                skill_file.read_text(encoding="utf-8")
                + "\n[missing](references/does-not-exist.md)\n",
                encoding="utf-8",
            )

            result = run_verify(root)

            self.assertEqual(result.returncode, 1)
            self.assertIn("broken link", result.stderr)

    def test_absolute_path_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture(Path(directory))
            skill_file = root / "skills" / "minority-harness-engineering" / "SKILL.md"
            skill_file.write_text(
                skill_file.read_text(encoding="utf-8") + "\n参考 /Users/example/private\n",
                encoding="utf-8",
            )

            result = run_verify(root)

            self.assertEqual(result.returncode, 1)
            self.assertIn("absolute path", result.stderr)

    @staticmethod
    def _fixture(directory: Path) -> Path:
        root = directory / "repo"
        shutil.copytree(SKILL, root / "skills" / "minority-harness-engineering")
        return root


if __name__ == "__main__":
    unittest.main()
