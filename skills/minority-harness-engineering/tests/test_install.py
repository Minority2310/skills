from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
INSTALL = SKILL / "install.sh"


def run_install(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["sh", str(INSTALL), *args], text=True, capture_output=True)


class InstallTest(unittest.TestCase):
    def test_installs_all_adapters(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            result = run_install("--project", str(project), "--agents", "all")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("harness:begin minority-harness-engineering", (project / "AGENTS.md").read_text())
            self.assertIn("harness:begin minority-harness-engineering", (project / "GEMINI.md").read_text())
            self.assertTrue((project / ".claude/skills/minority-harness-engineering/SKILL.md").is_file())
            self.assertTrue((project / ".cursor/rules/minority-harness-engineering.mdc").is_file())
            self.assertTrue(
                (project / ".harness/skills/minority-harness-engineering/SKILL.md").is_file()
            )
            self.assertTrue((project / ".harness/install-manifest.txt").is_file())

    def test_second_install_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            run_install("--project", str(project), "--agents", "all")
            first = (project / "AGENTS.md").read_text(encoding="utf-8")

            result = run_install("--project", str(project), "--agents", "all")

            self.assertEqual(result.returncode, 0, result.stderr)
            second = (project / "AGENTS.md").read_text(encoding="utf-8")
            self.assertEqual(first, second)
            self.assertEqual(second.count("harness:begin minority-harness-engineering"), 1)

    def test_uninstall_removes_created_content(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            run_install("--project", str(project), "--agents", "all")

            result = run_install("--project", str(project), "--uninstall")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((project / "AGENTS.md").exists())
            self.assertFalse((project / "GEMINI.md").exists())
            self.assertFalse((project / ".claude/skills/minority-harness-engineering/SKILL.md").exists())
            self.assertFalse((project / ".cursor/rules/minority-harness-engineering.mdc").exists())
            self.assertFalse((project / ".harness/skills/minority-harness-engineering").exists())
            self.assertFalse((project / ".harness/install-manifest.txt").exists())

    def test_uninstall_keeps_existing_agents_content(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "AGENTS.md").write_text("# Team rules\n", encoding="utf-8")
            run_install("--project", str(project), "--agents", "generic")

            result = run_install("--project", str(project), "--uninstall")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                (project / "AGENTS.md").read_text(encoding="utf-8").strip(),
                "# Team rules",
            )

    def test_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            result = run_install("--project", str(project), "--agents", "all", "--dry-run")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(list(project.iterdir()), [])
            self.assertIn("[dry-run]", result.stdout)

    def test_uninstall_dry_run_keeps_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            run_install("--project", str(project), "--agents", "generic")
            before = (project / "AGENTS.md").read_text(encoding="utf-8")

            result = run_install("--project", str(project), "--uninstall", "--dry-run")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((project / "AGENTS.md").read_text(encoding="utf-8"), before)
            self.assertTrue((project / ".harness/install-manifest.txt").is_file())

    def test_unknown_agent_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = run_install("--project", directory, "--agents", "unknown")

            self.assertEqual(result.returncode, 2)
            self.assertIn("未知智能体", result.stderr)

    def test_installed_copy_is_self_contained(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            run_install("--project", str(project), "--agents", "generic")
            installed = project / ".harness/skills/minority-harness-engineering"

            result = subprocess.run(
                [sys.executable, str(installed / "scripts" / "lint_portability.py")],
                text=True,
                capture_output=True,
            )
            scaffold = subprocess.run(
                [
                    sys.executable,
                    str(installed / "scripts" / "scaffold.py"),
                    "--stack",
                    "node-ts",
                    "--name",
                    "Demo",
                    "--dir",
                    str(project / "demo"),
                    "--dry-run",
                ],
                text=True,
                capture_output=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(scaffold.returncode, 0, scaffold.stderr)
            self.assertIn("package.json", scaffold.stdout)


if __name__ == "__main__":
    unittest.main()
