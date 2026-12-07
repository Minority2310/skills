from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "minority-harness-engineering"
VERIFY = REPO / "scripts" / "verify_repo.py"


def run_verify(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(VERIFY), "--root", str(root)],
        text=True,
        capture_output=True,
    )


class VerifyRepoTest(unittest.TestCase):
    def test_repository_passes(self) -> None:
        result = run_verify(REPO)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("publish check passed", result.stdout)

    def test_second_skill_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture(Path(directory))
            self._add_skill(root, "second-skill")

            result = run_verify(root)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("2 skill(s)", result.stdout)

    def test_duplicate_skill_name_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture(Path(directory))
            extra = root / "skills" / "other-dir"
            extra.mkdir(parents=True)
            (extra / "SKILL.md").write_text(
                "---\nname: minority-harness-engineering\ndescription: duplicate name\n---\n",
                encoding="utf-8",
            )

            result = run_verify(root)

            self.assertEqual(result.returncode, 1)
            self.assertIn("duplicate skill name", result.stderr)

    def test_skill_missing_from_plugin_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture(Path(directory))
            self._copy_plugin_dir(root)
            self._add_skill(root, "second-skill")

            result = run_verify(root)

            self.assertEqual(result.returncode, 1)
            self.assertIn("skill not listed in plugin", result.stderr)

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

    def test_plugin_bad_version_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture(Path(directory))
            self._copy_plugin_dir(root)
            plugin_file = root / ".claude-plugin" / "plugin.json"
            plugin = json.loads(plugin_file.read_text(encoding="utf-8"))
            plugin["version"] = "latest"
            plugin_file.write_text(json.dumps(plugin), encoding="utf-8")

            result = run_verify(root)

            self.assertEqual(result.returncode, 1)
            self.assertIn("version must be semantic", result.stderr)

    def test_marketplace_source_mismatch_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture(Path(directory))
            self._copy_plugin_dir(root)
            marketplace_file = root / ".claude-plugin" / "marketplace.json"
            marketplace = json.loads(marketplace_file.read_text(encoding="utf-8"))
            marketplace["plugins"][0]["source"] = "./plugins/elsewhere"
            marketplace_file.write_text(json.dumps(marketplace), encoding="utf-8")

            result = run_verify(root)

            self.assertEqual(result.returncode, 1)
            self.assertIn("unreachable plugin source", result.stderr)

    @staticmethod
    def _fixture(directory: Path) -> Path:
        root = directory / "repo"
        shutil.copytree(SKILL, root / "skills" / "minority-harness-engineering")
        return root

    @staticmethod
    def _copy_plugin_dir(root: Path) -> None:
        shutil.copytree(REPO / ".claude-plugin", root / ".claude-plugin")

    @staticmethod
    def _add_skill(root: Path, name: str) -> None:
        skill_dir = root / "skills" / name
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: A second test skill.\n---\n\n# {name}\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    unittest.main()
