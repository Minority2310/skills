#!/usr/bin/env python3
"""Fail when the portable skill package leaks platform-specific assumptions."""

from __future__ import annotations

import re
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SELF = Path(__file__).resolve()
SKIP_DIRS = {"tests", "__pycache__", "node_modules", "dist", "target", ".venv"}

BLOCKLIST = [
    (re.compile(r"\bCodex\b"), "platform name"),
    (re.compile(r"\bClaude\b"), "platform name"),
    (re.compile(r"\bCursor\b"), "platform name"),
    (re.compile(r"\bGemini\b"), "platform name"),
    (re.compile(r"\bOpenAI\b"), "platform name"),
    (re.compile(r"CODEX_HOME"), "platform path variable"),
    (re.compile(r"(^|[\\/])\.codex[\\/]"), "platform directory"),
    (re.compile(r"agents/openai\.yaml"), "platform metadata"),
    (re.compile(r"apply_patch"), "platform tool name"),
    (re.compile(r"\bsubagent\b", re.I), "platform concept"),
    (re.compile(r"\bplan mode\b", re.I), "platform concept"),
    (re.compile(r"(^|[^A-Za-z])/(Users|home)/"), "absolute user path"),
    (re.compile(r"[A-Za-z]:\\(?![ntr])"), "absolute windows path"),
]

SCAN_SUFFIXES = {
    ".md", ".json", ".py", ".js", ".mjs", ".ts", ".tsx", ".vue",
    ".go", ".rs", ".yml", ".yaml", ".toml", ".sh", ".tmpl",
}
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def scan_text(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    for number, line in enumerate(text.splitlines(), start=1):
        for pattern, label in BLOCKLIST:
            if pattern.search(line):
                errors.append(f"{path.relative_to(SKILL_ROOT)}:{number}: {label}")

    if path.name == "SKILL.md":
        frontmatter = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        if not frontmatter:
            errors.append(f"{path.relative_to(SKILL_ROOT)}: missing frontmatter")
        else:
            keys = [
                line.split(":", 1)[0].strip()
                for line in frontmatter.group(1).splitlines()
                if ":" in line and not line.startswith((" ", "\t"))
            ]
            extra = [key for key in keys if key not in {"name", "description"}]
            if extra:
                errors.append(
                    f"{path.relative_to(SKILL_ROOT)}: unsupported frontmatter keys: {', '.join(extra)}"
                )

    for match in LINK_RE.finditer(text):
        target = match.group(1).split("#", 1)[0].strip()
        if not target or "://" in target or target.startswith("mailto:"):
            continue
        if not (path.parent / target).resolve().exists():
            errors.append(f"{path.relative_to(SKILL_ROOT)}: broken link: {target}")
    return errors


def main() -> int:
    errors: list[str] = []
    for path in sorted(SKILL_ROOT.rglob("*")):
        if not path.is_file() or path == SELF:
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(SKILL_ROOT).parts):
            continue
        if path.suffix not in SCAN_SUFFIXES:
            continue
        errors.extend(scan_text(path))

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(f"portability check failed: {len(errors)} issue(s)", file=sys.stderr)
        return 1

    print("portability check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
