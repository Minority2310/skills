from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
SCAFFOLD = SKILL / "scripts" / "scaffold.py"


def run_scaffold(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCAFFOLD), *args],
        text=True,
        capture_output=True,
    )


class ScaffoldTest(unittest.TestCase):
    def test_node_scaffold_renders_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "app"
            result = run_scaffold("--stack", "node-ts", "--name", "My App", "--dir", str(target))

            self.assertEqual(result.returncode, 0, result.stderr)
            package = json.loads((target / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(package["name"], "my-app")
            self.assertTrue((target / "src" / "core.ts").is_file())
            self.assertTrue((target / "docs" / "00-intake.md").is_file())
            self.assertTrue((target / ".githooks" / "pre-commit").is_file())
            metadata = json.loads(
                (target / ".harness" / "scaffold.json").read_text(encoding="utf-8")
            )
            self.assertEqual(metadata["generated_by"], "minority-harness-engineering")
            manifest = json.loads((SKILL / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(metadata["version"], manifest["version"])
            for path in target.rglob("*"):
                if path.is_file():
                    text = path.read_text(encoding="utf-8")
                    self.assertNotIn("{{", text, f"unrendered token in {path}")

    def test_python_scaffold_uses_snake_case_package(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "app"
            result = run_scaffold("--stack", "python", "--name", "My Fancy App", "--dir", str(target))

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((target / "src" / "my_fancy_app" / "core.py").is_file())
            project = (target / "pyproject.toml").read_text(encoding="utf-8")
            self.assertIn('name = "my-fancy-app"', project)
            self.assertIn('packages = ["src/my_fancy_app"]', project)

    def test_non_empty_target_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "app"
            target.mkdir()
            (target / "keep.txt").write_text("x", encoding="utf-8")

            result = run_scaffold("--stack", "node-ts", "--name", "Demo", "--dir", str(target))

            self.assertEqual(result.returncode, 3)
            self.assertEqual((target / "keep.txt").read_text(encoding="utf-8"), "x")

    def test_force_writes_into_non_empty_target(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "app"
            target.mkdir()
            (target / "keep.txt").write_text("x", encoding="utf-8")

            result = run_scaffold(
                "--stack", "node-ts", "--name", "Demo", "--dir", str(target), "--force"
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((target / "keep.txt").is_file())
            self.assertTrue((target / "package.json").is_file())

    def test_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "app"
            result = run_scaffold(
                "--stack", "node-ts", "--name", "Demo", "--dir", str(target), "--dry-run"
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(target.exists())
            self.assertIn("package.json", result.stdout)

    def test_repeat_run_is_identical(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "app"
            first = run_scaffold("--stack", "python", "--name", "Demo", "--dir", str(target))
            self.assertEqual(first.returncode, 0, first.stderr)
            before = self._digest(target)

            second = run_scaffold(
                "--stack", "python", "--name", "Demo", "--dir", str(target), "--force"
            )
            self.assertEqual(second.returncode, 0, second.stderr)

            self.assertEqual(before, self._digest(target))

    def test_invalid_name_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = run_scaffold(
                "--stack", "node-ts", "--name", "1 demo", "--dir", str(Path(directory) / "app")
            )

            self.assertEqual(result.returncode, 2)

    def test_owner_is_rendered(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "app"
            run_scaffold(
                "--stack", "node-ts", "--name", "Demo", "--dir", str(target), "--owner", "team"
            )

            content = (target / "CODEOWNERS").read_text(encoding="utf-8")
            self.assertIn("@team", content)

    def test_every_stack_generates_expected_files(self) -> None:
        expected = {
            "node-ts": ["package.json", "src/core.ts"],
            "python": ["pyproject.toml", "src/demo_app/core.py"],
            "go": ["go.mod", "cmd/server/main.go", "internal/api/router.go"],
            "rust": ["Cargo.toml", "src/main.rs", "tests/api.rs"],
            "react": ["index.html", "src/App.tsx"],
            "vue": ["src/App.vue", "eslint.config.js"],
            "next": ["next.config.ts", "app/page.tsx"],
        }
        with tempfile.TemporaryDirectory() as directory:
            for stack, files in expected.items():
                with self.subTest(stack=stack):
                    target = Path(directory) / stack
                    result = run_scaffold(
                        "--stack", stack, "--name", "Demo App", "--dir", str(target)
                    )

                    self.assertEqual(result.returncode, 0, result.stderr)
                    for name in files:
                        self.assertTrue((target / name).is_file(), f"{stack}: {name}")
                    for path in target.rglob("*"):
                        if path.is_file() and path.suffix != ".vue":
                            self.assertNotIn(
                                "{{", path.read_text(encoding="utf-8"), f"{stack}: {path}"
                            )

    def test_go_module_and_rust_crate_are_derived_from_slug(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            go = Path(directory) / "go"
            rust = Path(directory) / "rust"
            run_scaffold("--stack", "go", "--name", "Demo App", "--dir", str(go))
            run_scaffold("--stack", "rust", "--name", "Demo App", "--dir", str(rust))

            self.assertIn("module example.com/demo-app", (go / "go.mod").read_text())
            self.assertIn('name = "demo-app"', (rust / "Cargo.toml").read_text())
            self.assertIn("use demo_app::", (rust / "src" / "main.rs").read_text())

    def test_all_stacks_are_idempotent(self) -> None:
        stacks = ("node-ts", "python", "go", "rust", "react", "vue", "next")
        with tempfile.TemporaryDirectory() as directory:
            for stack in stacks:
                with self.subTest(stack=stack):
                    target = Path(directory) / stack
                    first = run_scaffold(
                        "--stack", stack, "--name", "Demo App", "--dir", str(target)
                    )
                    self.assertEqual(first.returncode, 0, first.stderr)
                    before = self._digest(target)

                    second = run_scaffold(
                        "--stack", stack, "--name", "Demo App", "--dir", str(target), "--force"
                    )
                    self.assertEqual(second.returncode, 0, second.stderr)
                    self.assertEqual(before, self._digest(target))

    def test_javascript_stacks_share_the_secret_scanner(self) -> None:
        stacks = ("node-ts", "react", "vue", "next")
        with tempfile.TemporaryDirectory() as directory:
            for stack in stacks:
                with self.subTest(stack=stack):
                    target = Path(directory) / stack
                    run_scaffold("--stack", stack, "--name", "Demo", "--dir", str(target))
                    self.assertTrue((target / "scripts" / "check-secrets.mjs").is_file())

    @staticmethod
    def _digest(root: Path) -> dict[str, str]:
        digests: dict[str, str] = {}
        for path in sorted(root.rglob("*")):
            if path.is_file():
                relative = str(path.relative_to(root))
                digests[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
        return digests


if __name__ == "__main__":
    unittest.main()
