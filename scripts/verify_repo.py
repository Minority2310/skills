#!/usr/bin/env python3
"""Validate that every skill in the repository is safe to publish and install."""

from __future__ import annotations

import argparse
import json
import re
import stat
import sys
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".agents",
    ".claude",
    ".cursor",
    ".harness",
    ".tmp",
    ".venv",
    "dist",
    "node_modules",
    "target",
    "__pycache__",
}
TEXT_SUFFIXES = {
    ".md",
    ".json",
    ".py",
    ".sh",
    ".snippet",
    ".tmpl",
    ".mdc",
    ".yml",
    ".yaml",
    ".toml",
}
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
ABSOLUTE_PATH_PATTERNS = (
    re.compile(r"(^|[^A-Za-z])/(Users|home)/"),
    re.compile(r"[A-Za-z]:\\(?![ntr])"),
)
VERSION_RE = re.compile(r"^\d+\.\d+(\.\d+)?$")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            files.append(path)
    return files


def find_skills(root: Path) -> list[Path]:
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return []
    return sorted(
        path.parent
        for path in skills_dir.rglob("SKILL.md")
        if not any(part in SKIP_DIRS for part in path.relative_to(root).parts)
    )


def has_executable_bit(path: Path) -> bool:
    return bool(path.stat().st_mode & stat.S_IXUSR)


def check_frontmatter(skill_file: Path, expected_name: str, errors: list[str]) -> None:
    text = skill_file.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        errors.append(f"{skill_file}: missing frontmatter")
        return

    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line[0].isspace() or ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")

    extra = sorted(set(values) - {"name", "description"})
    if extra:
        errors.append(f"{skill_file}: unsupported frontmatter keys: {', '.join(extra)}")
    for required in ("name", "description"):
        if not values.get(required):
            errors.append(f"{skill_file}: missing frontmatter field: {required}")
    name = values.get("name", "")
    if name and name != expected_name:
        errors.append(f"{skill_file}: name '{name}' does not match directory '{expected_name}'")
    if name and not NAME_RE.match(name):
        errors.append(f"{skill_file}: name must use lowercase letters, digits and hyphens")


def check_manifest(skill_dir: Path, errors: list[str]) -> None:
    manifest_path = skill_dir / "manifest.json"
    if not manifest_path.is_file():
        return
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        errors.append(f"{manifest_path}: invalid JSON: {error}")
        return

    if manifest.get("name") != skill_dir.name:
        errors.append(f"{manifest_path}: name must be '{skill_dir.name}'")
    version = str(manifest.get("version", ""))
    if not VERSION_RE.match(version):
        errors.append(f"{manifest_path}: version must be semantic, got '{version}'")

    entry = manifest.get("entry")
    if not entry or not (skill_dir / entry).is_file():
        errors.append(f"{manifest_path}: entry is missing or unreachable: {entry}")

    references = set(manifest.get("references", []))
    for phase in manifest.get("phases", []):
        reference = phase.get("reference")
        if reference:
            references.add(reference)
    for reference in sorted(references):
        if not (skill_dir / reference).is_file():
            errors.append(f"{manifest_path}: missing reference: {reference}")

    scripts = manifest.get("scripts", {})
    if not isinstance(scripts, dict) or not scripts:
        errors.append(f"{manifest_path}: scripts must be a non-empty object")
    else:
        for name, relative in scripts.items():
            path = skill_dir / relative
            if not path.is_file():
                errors.append(f"{manifest_path}: missing script '{name}': {relative}")

    stacks = [entry.get("id") for entry in manifest.get("stacks", [])]
    if len(stacks) != len(set(stacks)):
        errors.append(f"{manifest_path}: duplicate stack ids")


def check_text(skill_dir: Path, errors: list[str]) -> None:
    for path in iter_files(skill_dir):
        if path.suffix not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8")
        for number, line in enumerate(text.splitlines(), start=1):
            for pattern in ABSOLUTE_PATH_PATTERNS:
                if pattern.search(line):
                    errors.append(f"{path}:{number}: absolute path is not portable")

        if path.suffix == ".md":
            for match in LINK_RE.finditer(text):
                target = match.group(1).split("#", 1)[0].strip()
                if not target or "://" in target or target.startswith(("mailto:", "#")):
                    continue
                if not (path.parent / target).resolve().exists():
                    errors.append(f"{path}: broken link: {target}")


def check_executables(skill_dir: Path, errors: list[str]) -> None:
    scripts_dir = skill_dir / "scripts"
    for script in sorted(scripts_dir.glob("*.py")):
        if not has_executable_bit(script):
            errors.append(f"{script}: missing executable bit")
    install = skill_dir / "install.sh"
    if install.is_file() and not has_executable_bit(install):
        errors.append(f"{install}: missing executable bit")


def check_stray_lockfiles(root: Path, errors: list[str]) -> None:
    for path in iter_files(root):
        if path.name == "skills-lock.json":
            errors.append(f"{path}: generated lockfile must not be committed")


def check_plugin_manifests(root: Path, errors: list[str]) -> None:
    plugin_dir = root / ".claude-plugin"
    if not plugin_dir.is_dir():
        return

    manifests: dict[str, dict] = {}
    for filename in ("plugin.json", "marketplace.json"):
        path = plugin_dir / filename
        if not path.is_file():
            errors.append(f"{path}: missing plugin manifest")
            continue
        try:
            manifests[filename] = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            errors.append(f"{path}: invalid JSON: {error}")

    plugin = manifests.get("plugin.json")
    marketplace = manifests.get("marketplace.json")
    if plugin is None or marketplace is None:
        return

    if not NAME_RE.match(str(plugin.get("name", ""))):
        errors.append(f"{plugin_dir / 'plugin.json'}: name must use lowercase letters, digits and hyphens")
    if not VERSION_RE.match(str(plugin.get("version", ""))):
        errors.append(f"{plugin_dir / 'plugin.json'}: version must be semantic")

    skills = plugin.get("skills")
    if not isinstance(skills, list) or not skills:
        errors.append(f"{plugin_dir / 'plugin.json'}: skills must be a non-empty list")
    else:
        listed: set[Path] = set()
        for relative in skills:
            skill_file = root / relative / "SKILL.md"
            if not skill_file.is_file():
                errors.append(f"{plugin_dir / 'plugin.json'}: skill path has no SKILL.md: {relative}")
            else:
                listed.add(skill_file.parent.resolve())
        discovered = {path.resolve() for path in find_skills(root)}
        for missing in sorted(discovered - listed):
            errors.append(
                f"{plugin_dir / 'plugin.json'}: skill not listed in plugin: {missing.relative_to(root.resolve())}"
            )

    plugins = marketplace.get("plugins")
    if not isinstance(plugins, list) or not plugins:
        errors.append(f"{plugin_dir / 'marketplace.json'}: plugins must be a non-empty list")
        return
    for entry in plugins:
        if entry.get("name") != plugin.get("name"):
            errors.append(
                f"{plugin_dir / 'marketplace.json'}: plugin name '{entry.get('name')}' "
                f"does not match plugin.json"
            )
        source = entry.get("source")
        if source != "./" and not (root / str(source) / ".claude-plugin" / "plugin.json").is_file():
            errors.append(f"{plugin_dir / 'marketplace.json'}: unreachable plugin source: {source}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", help="repository root (default: inferred from this script)")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    errors: list[str] = []

    skills = find_skills(root)
    if not skills:
        errors.append(f"{root / 'skills'}: no SKILL.md found under skills/")

    seen_names: set[str] = set()
    for skill_dir in skills:
        check_frontmatter(skill_dir / "SKILL.md", skill_dir.name, errors)
        text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        match = FRONTMATTER_RE.match(text)
        if match:
            for line in match.group(1).splitlines():
                if line.startswith("name:"):
                    name = line.split(":", 1)[1].strip().strip('"').strip("'")
                    if name in seen_names:
                        errors.append(f"{skill_dir / 'SKILL.md'}: duplicate skill name: {name}")
                    seen_names.add(name)
        check_manifest(skill_dir, errors)
        check_text(skill_dir, errors)
        check_executables(skill_dir, errors)

    check_stray_lockfiles(root, errors)
    check_plugin_manifests(root, errors)

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(f"publish check failed: {len(errors)} issue(s)", file=sys.stderr)
        return 1

    names = ", ".join(sorted(path.name for path in skills))
    print(f"publish check passed: {len(skills)} skill(s): {names}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
