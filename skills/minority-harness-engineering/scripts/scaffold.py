#!/usr/bin/env python3
"""Generate a greenfield project skeleton from the bundled templates."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL_ROOT / "assets" / "templates"
MANIFEST = SKILL_ROOT / "manifest.json"
SUPPORTED = ("node-ts", "python", "go", "rust", "react", "vue", "next")
BASES = {
    "node-ts": ("js-shared",),
    "react": ("js-shared",),
    "vue": ("js-shared",),
    "next": ("js-shared",),
}
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9 _-]{1,63}$")
TOKEN_RE = re.compile(r"\{\{\s*([a-z_]+)\s*\}\}")
BINARY_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".ico",
    ".pdf",
    ".woff",
    ".woff2",
    ".ttf",
}


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return re.sub(r"-{2,}", "-", slug)


def package_name(slug: str) -> str:
    name = slug.replace("-", "_")
    if name[0].isdigit():
        name = f"pkg_{name}"
    return name


def render(text: str, values: dict[str, str]) -> str:
    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        return values.get(key, match.group(0))

    rendered = TOKEN_RE.sub(replace, text)
    known = "|".join(re.escape(key) for key in values)
    leftover = re.search(r"\{\{\s*(" + known + r")\s*\}\}", rendered)
    if leftover:
        raise KeyError(f"unrendered template token: {leftover.group(1)}")
    return rendered


def iter_files(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.rglob("*")
        if path.is_file() and path.name != ".DS_Store"
    )


def target_path(relative: Path, values: dict[str, str]) -> Path:
    parts = [render(part, values) for part in relative.parts]
    if parts[-1].endswith(".tmpl"):
        parts[-1] = parts[-1][: -len(".tmpl")]
    return Path(*parts)


def collect(stack: str, values: dict[str, str]) -> list[tuple[Path, Path]]:
    pairs: list[tuple[Path, Path]] = []
    seen: set[Path] = set()
    roots = [TEMPLATES / "common"]
    roots.extend(TEMPLATES / base for base in BASES.get(stack, ()))
    roots.append(TEMPLATES / stack)
    for root in roots:
        if not root.is_dir():
            raise FileNotFoundError(f"missing template directory: {root}")
        for source in iter_files(root):
            relative = target_path(source.relative_to(root), values)
            if relative in seen:
                raise ValueError(f"duplicate template output: {relative}")
            seen.add(relative)
            pairs.append((source, relative))
    return pairs


def write_file(source: Path, destination: Path, values: dict[str, str]) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.suffix.lower() in BINARY_SUFFIXES:
        shutil.copyfile(source, destination)
        return
    text = source.read_text(encoding="utf-8")
    destination.write_text(render(text, values), encoding="utf-8")
    if source.name.startswith(".") and source.parent.name == ".githooks":
        destination.chmod(0o755)


def build_values(args: argparse.Namespace) -> dict[str, str]:
    slug = slugify(args.name)
    return {
        "project_name": args.name.strip(),
        "project_slug": slug,
        "package_name": package_name(slug),
        "crate_name": slug.replace("-", "_"),
        "go_module": f"example.com/{slug}",
        "project_owner": args.owner.strip() or slug,
        "stack": args.stack,
        "year": str(args.year),
    }


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="scaffold.py",
        description="Generate a greenfield project skeleton.",
    )
    parser.add_argument("--stack", required=True, choices=SUPPORTED)
    parser.add_argument("--name", required=True, help="project display name")
    parser.add_argument("--dir", help="target directory (default: ./<slug>)")
    parser.add_argument("--owner", default="", help="CODEOWNERS handle, without @")
    parser.add_argument("--year", type=int, default=2026)
    parser.add_argument("--dry-run", action="store_true", help="print files, write nothing")
    parser.add_argument("--force", action="store_true", help="write into a non-empty directory")
    args = parser.parse_args(argv)

    if args.name.strip() == "" or not NAME_RE.match(args.name.strip()):
        parser.error("--name must start with a letter and contain only letters, digits, spaces, - or _")
    if args.name.strip() != args.name.strip().strip():
        parser.error("--name must not have leading or trailing spaces")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    values = build_values(args)

    if not values["project_slug"]:
        print("error: --name must produce a non-empty slug", file=sys.stderr)
        return 2

    destination = Path(args.dir) if args.dir else Path.cwd() / values["project_slug"]
    if destination.exists():
        entries = [entry for entry in destination.iterdir()]
        if entries and not args.force:
            print(
                f"error: target directory is not empty: {destination} (use --force to overwrite)",
                file=sys.stderr,
            )
            return 3

    try:
        pairs = collect(args.stack, values)
    except (FileNotFoundError, ValueError, KeyError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 4

    if args.dry_run:
        print(f"stack: {args.stack}")
        print(f"target: {destination}")
        for _, relative in pairs:
            print(f"  {relative}")
        return 0

    destination.mkdir(parents=True, exist_ok=True)
    for source, relative in pairs:
        write_file(source, destination / relative, values)

    metadata = {
        "generated_by": "minority-harness-engineering",
        "version": json.loads(MANIFEST.read_text(encoding="utf-8"))["version"],
        "stack": args.stack,
        "project_name": values["project_name"],
        "project_slug": values["project_slug"],
    }
    state = destination / ".harness" / "scaffold.json"
    state.parent.mkdir(parents=True, exist_ok=True)
    state.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"created {len(pairs)} files in {destination}")
    print("next: read docs/00-intake.md and run the six phases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
