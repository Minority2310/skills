from __future__ import annotations

import unittest
from pathlib import Path

TEMPLATES = (
    Path(__file__).resolve().parent.parent
    / "skills"
    / "minority-harness-engineering"
    / "assets"
    / "templates"
)


class TemplateTest(unittest.TestCase):
    def test_six_stage_documents_exist(self) -> None:
        docs = TEMPLATES / "common" / "docs"
        for name in (
            "00-intake.md",
            "01-stack.md",
            "02-architecture.md",
            "03-api.md",
            "04-verification.md",
            "05-deployment.md",
        ):
            path = docs / name
            self.assertTrue(path.is_file(), name)
            self.assertGreater(len(path.read_text(encoding="utf-8")), 100)

    def test_verification_matrix_has_three_levels(self) -> None:
        content = (TEMPLATES / "common" / "docs" / "04-verification.md").read_text(encoding="utf-8")
        for level in ("L1", "L2", "L3"):
            self.assertIn(level, content)

    def test_insight_documents_exist(self) -> None:
        harness = TEMPLATES / "common" / "docs" / "harness"
        self.assertTrue((harness / "evidence.md").is_file())
        self.assertTrue((harness / "decisions.md").is_file())

    def test_stack_templates_expose_a_check_entry(self) -> None:
        for stack in ("node-ts", "python", "go", "rust", "react", "vue", "next"):
            content = (TEMPLATES / stack / "Makefile").read_text(encoding="utf-8")
            self.assertIn("check:", content)
            self.assertIn("check-fast:", content)


if __name__ == "__main__":
    unittest.main()
