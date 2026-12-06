from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "minority-harness-engineering" / "SKILL.md"


class SkillTest(unittest.TestCase):
    def setUp(self) -> None:
        self.text = SKILL.read_text(encoding="utf-8")

    def test_declares_all_six_phases(self) -> None:
        for phase in ("G0", "G1", "G2", "G3", "G4", "G5"):
            self.assertIn(phase, self.text)

    def test_declares_hard_gates(self) -> None:
        self.assertIn("G0、G1、G2 是硬门禁", self.text)
        self.assertIn("不得跳步", self.text)

    def test_routes_to_every_reference(self) -> None:
        for name in (
            "01-intake.md",
            "02-stack-selection.md",
            "03-architecture-api.md",
            "04-deterministic-checks.md",
            "05-verification.md",
            "06-deployment.md",
        ):
            self.assertIn(name, self.text)

    def test_explains_invocation_and_first_action(self) -> None:
        self.assertIn("## 调用方式", self.text)
        self.assertIn("## 开始动作", self.text)
        self.assertIn("npx skills add", self.text)
        self.assertIn("references/01-intake.md", self.text)

    def test_no_code_before_contract_freeze(self) -> None:
        self.assertIn("G2 契约没冻结，不写业务代码", self.text)

    def test_stays_short(self) -> None:
        self.assertLessEqual(len(self.text.splitlines()), 120)

    def test_description_is_single_line_and_scoped(self) -> None:
        frontmatter = re.match(r"^---\n(.*?)\n---\n", self.text, re.S)
        self.assertIsNotNone(frontmatter)
        description = [
            line
            for line in (frontmatter.group(1) if frontmatter else "").splitlines()
            if line.startswith("description:")
        ]
        self.assertEqual(len(description), 1)
        self.assertIn("greenfield", description[0])
