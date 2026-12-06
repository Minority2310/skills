from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".git", ".venv", "__pycache__", "dist", ".mypy_cache", ".ruff_cache", ".pytest_cache"}
PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key"),
    (re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"api[_-]?key\s*[:=]\s*['\"][A-Za-z0-9_-]{16,}['\"]", re.I), "hardcoded api key"),
    (re.compile(r"secret\s*[:=]\s*['\"][A-Za-z0-9_-]{16,}['\"]", re.I), "hardcoded secret"),
]
SUFFIXES = {".py", ".toml", ".yaml", ".yml", ".sh", ".json", ".env"}


def walk(directory: Path) -> list[Path]:
    files: list[Path] = []
    for path in directory.iterdir():
        if path.name in SKIP:
            continue
        if path.is_dir():
            files.extend(walk(path))
        elif path.suffix in SUFFIXES or path.name == ".env":
            files.append(path)
    return files


def main() -> int:
    failed = False
    for file in walk(ROOT):
        for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), start=1):
            for pattern, label in PATTERNS:
                if pattern.search(line):
                    failed = True
                    print(f"{file.relative_to(ROOT)}:{number}: {label}", file=sys.stderr)
    if failed:
        print("secret scan failed", file=sys.stderr)
        return 1
    print("secret scan passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
