from __future__ import annotations

import json
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "minority-harness-engineering"


class ManifestTest(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads((SKILL / "manifest.json").read_text(encoding="utf-8"))

    def test_entry_exists(self) -> None:
        self.assertTrue((SKILL / self.manifest["entry"]).is_file())

    def test_six_phases_are_declared(self) -> None:
        phases = self.manifest["phases"]
        self.assertEqual([phase["id"] for phase in phases], ["G0", "G1", "G2", "G3", "G4", "G5"])
        for phase in phases:
            self.assertTrue((SKILL / phase["reference"]).is_file(), phase["reference"])

    def test_references_exist(self) -> None:
        for reference in self.manifest["references"]:
            self.assertTrue((SKILL / reference).is_file(), reference)

    def test_scripts_exist(self) -> None:
        for script in self.manifest["scripts"].values():
            self.assertTrue((SKILL / script).is_file(), script)

    def test_scaffold_capability_matches_stacks(self) -> None:
        stacks = {entry["id"]: entry["scaffold"] for entry in self.manifest["stacks"]}
        self.assertEqual(
            stacks,
            {
                "node-ts": True,
                "python": True,
                "go": True,
                "rust": True,
                "react": True,
                "vue": True,
                "next": True,
            },
        )


if __name__ == "__main__":
    unittest.main()
