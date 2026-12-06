#!/usr/bin/env python3
"""End-to-end validation for generated scaffolds, including negative cases."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Optional

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCAFFOLD = SKILL_ROOT / "scripts" / "scaffold.py"
DEFAULT_WORKDIR = Path(tempfile.gettempdir()) / "minority-harness-engineering-validate"

ALL_STACKS = ("node-ts", "python", "go", "rust", "react", "vue", "next")
JS_STACKS = ("node-ts", "react", "vue", "next")
SPECS = {
    "node-ts": {"budget": 90, "kind": "js", "ready": "node_modules"},
    "python": {"budget": 90, "kind": "python", "ready": ".venv"},
    "go": {"budget": 90, "kind": "go", "ready": "go.mod"},
    "rust": {"budget": 240, "kind": "rust", "ready": "Cargo.lock"},
    "react": {"budget": 90, "kind": "js", "ready": "node_modules"},
    "vue": {"budget": 120, "kind": "js", "ready": "node_modules"},
    "next": {"budget": 180, "kind": "js", "ready": "node_modules"},
}

NegativeCase = tuple[str, list[str], Optional[Path], str, Optional[Path]]


def run(
    command: list[str],
    cwd: Path,
    env: dict[str, str],
    timeout: int = 300,
) -> tuple[int, str]:
    try:
        result = subprocess.run(
            command,
            cwd=str(cwd),
            env=env,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
    except FileNotFoundError as error:
        return 127, str(error)
    except subprocess.TimeoutExpired:
        return 124, f"timeout after {timeout}s"
    return result.returncode, result.stdout + result.stderr


def scaffold(stack: str, destination: Path) -> None:
    if destination.exists():
        shutil.rmtree(destination)
    code, output = run(
        [
            sys.executable,
            str(SCAFFOLD),
            "--stack",
            stack,
            "--name",
            "Harness Demo",
            "--dir",
            str(destination),
        ],
        cwd=SKILL_ROOT,
        env=os.environ.copy(),
    )
    if code != 0:
        raise RuntimeError(f"scaffold failed for {stack}:\n{output}")


def environment(destination: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["UV_CACHE_DIR"] = str(destination.parent / "uv-cache")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["NEXT_TELEMETRY_DISABLED"] = "1"
    env["GOCACHE"] = str(destination.parent / "go-cache")
    env["GOTMPDIR"] = str(destination.parent / "go-tmp")
    (destination.parent / "go-cache").mkdir(parents=True, exist_ok=True)
    (destination.parent / "go-tmp").mkdir(parents=True, exist_ok=True)
    return env


def setup_command(stack: str) -> list[str]:
    if stack in JS_STACKS:
        return ["pnpm", "install"]
    if stack == "python":
        return ["uv", "sync", "--all-groups"]
    if stack == "rust":
        return ["cargo", "fetch"]
    return ["go", "mod", "download"]


def is_ready(stack: str, destination: Path) -> tuple[bool, str]:
    ready = SPECS[stack]["ready"]
    if ready is None:
        return True, ""
    path = destination / str(ready)
    command = " ".join(setup_command(stack))
    if stack in ("rust", "go"):
        return path.is_file(), command
    return path.is_dir(), command


def negative_cases(stack: str, destination: Path) -> list[NegativeCase]:
    kind = SPECS[stack]["kind"]

    if kind == "js":
        base = destination / ("app" if stack == "next" else "src")
        extension = "tsx" if stack == "next" else "ts"
        cases: list[NegativeCase] = [
            (
                "type",
                ["typecheck"],
                base / f"__harness_bad.{extension}",
                'export const bad: number = "not a number";\n',
                None,
            ),
            (
                "lint",
                ["lint"],
                base / f"__harness_bad_lint.{extension}",
                "const unused = 1;\n",
                None,
            ),
            (
                "test",
                ["test"],
                base / f"__harness_bad.test.{extension}",
                "import { expect, it } from 'vitest';\nit('fails', () => { expect(1).toBe(2); });\n",
                None,
            ),
        ]
        if stack == "vue":
            cases.append(
                (
                    "sfc-type",
                    ["typecheck"],
                    base / "__HarnessBad.vue",
                    '<script setup lang="ts">\nconst bad: number = "not a number";\n</script>\n\n<template><p>{{ bad }}</p></template>\n',
                    None,
                )
            )
        return cases

    if kind == "python":
        packages = [
            path
            for path in (destination / "src").iterdir()
            if path.is_dir() and (path / "__init__.py").is_file()
        ]
        package = packages[0].name
        return [
            (
                "type",
                ["typecheck"],
                destination / "src" / package / "__harness_bad.py",
                'def bad() -> int:\n    return "not an int"\n',
                None,
            ),
            (
                "lint",
                ["lint"],
                destination / "src" / package / "__harness_bad.py",
                "import os\n",
                None,
            ),
            (
                "test",
                ["test"],
                destination / "tests" / "test___harness_bad.py",
                "def test_fails() -> None:\n    assert False\n",
                None,
            ),
        ]

    if kind == "go":
        return [
            (
                "type",
                ["typecheck"],
                destination / "internal" / "harnessbad" / "bad.go",
                'package harnessbad\n\nvar Bad int = "not an int"\n',
                None,
            ),
            (
                "format",
                ["format"],
                destination / "internal" / "harnessbad" / "bad.go",
                "package harnessbad\n\nvar  Bad=1\n",
                None,
            ),
            (
                "test",
                ["test"],
                destination / "internal" / "harnessbad" / "bad_test.go",
                'package harnessbad\n\nimport "testing"\n\nfunc TestBad(t *testing.T) {\n\tt.Fatal("fails")\n}\n',
                None,
            ),
        ]

    lib = destination / "src" / "lib.rs"
    return [
        (
            "type",
            ["typecheck"],
            None,
            '\npub fn __harness_bad() -> i32 { "not an int" }\n',
            lib,
        ),
        (
            "format",
            ["format"],
            None,
            "\npub fn __harness_bad ()->i32{1}\n",
            lib,
        ),
        (
            "test",
            ["test"],
            destination / "tests" / "__harness_bad.rs",
            "#[test]\nfn fails() {\n    assert!(false);\n}\n",
            None,
        ),
    ]


def validate(stack: str, workdir: Path, do_setup: bool, keep: bool, reuse: bool) -> int:
    destination = workdir / stack
    failures = 0
    budget = int(SPECS[stack]["budget"])

    ready, command = is_ready(stack, destination)
    if not (reuse and ready):
        scaffold(stack, destination)
        ready, command = is_ready(stack, destination)
    env = environment(destination)

    if do_setup:
        started = time.monotonic()
        code, output = run(setup_command(stack), destination, env, timeout=600)
        elapsed = time.monotonic() - started
        if code != 0:
            print(f"[{stack}] setup: FAIL ({elapsed:.1f}s)")
            print(output)
            return 1
        print(f"[{stack}] setup: PASS ({elapsed:.1f}s)")
    elif not ready:
        print(f"[{stack}] setup: MISSING ({command})", file=sys.stderr)
        return 2

    started = time.monotonic()
    code, output = run(["make", "check"], destination, env, timeout=budget + 300)
    elapsed = time.monotonic() - started
    status = "PASS" if code == 0 else "FAIL"
    print(f"[{stack}] positive: {status} ({elapsed:.1f}s)")
    if code != 0:
        failures += 1
        print(output)
    elif elapsed > budget:
        failures += 1
        print(f"[{stack}] positive: FAIL (over {budget}s budget)")

    for name, arguments, path, content, append_to in negative_cases(stack, destination):
        target = path if path is not None else append_to
        assert target is not None
        backup: str | None = target.read_text(encoding="utf-8") if target.exists() else None
        target.parent.mkdir(parents=True, exist_ok=True)
        if append_to is not None:
            target.write_text((backup or "") + content, encoding="utf-8")
        else:
            target.write_text(content, encoding="utf-8")
        try:
            code, output = run(["make", *arguments], destination, env, timeout=budget + 120)
        finally:
            if backup is not None:
                target.write_text(backup, encoding="utf-8")
            else:
                target.unlink(missing_ok=True)
        blocked = code != 0
        print(f"[{stack}] {name}: {'PASS (blocked)' if blocked else 'FAIL (not blocked)'}")
        if not blocked:
            failures += 1
            print(output)

    if not keep:
        shutil.rmtree(destination, ignore_errors=True)

    return 0 if failures == 0 else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate generated scaffolds.")
    parser.add_argument("--stack", choices=("all", *ALL_STACKS), default="all")
    parser.add_argument("--workdir", type=Path, default=DEFAULT_WORKDIR)
    parser.add_argument("--setup", action="store_true", help="install dependencies before checking")
    parser.add_argument("--keep", action="store_true", help="keep generated fixtures")
    parser.add_argument("--reuse", action="store_true", help="reuse an existing fixture with dependencies")
    args = parser.parse_args(argv)

    stacks = list(ALL_STACKS) if args.stack == "all" else [args.stack]
    args.workdir.mkdir(parents=True, exist_ok=True)

    failures = 0
    for stack in stacks:
        failures += validate(stack, args.workdir, args.setup, args.keep, args.reuse)

    if failures:
        print(f"validation failed: {failures} issue(s)", file=sys.stderr)
        return 1
    print("validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
