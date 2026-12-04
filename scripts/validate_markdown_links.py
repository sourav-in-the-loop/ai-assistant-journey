#!/usr/bin/env python3
"""Validate local Markdown links and image paths in the portfolio repository."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SCAN_ROOTS = (ROOT / "README.md", ROOT / "docs", ROOT / "examples")
LINK = re.compile(r"!?(?:\[[^\]]*\])\(\s*(?:<([^>]+)>|([^\s)]+))(?:\s+[^)]*)?\)", re.MULTILINE)
FENCE = re.compile(r"^[ \t]*\x60{3,}[^\n]*\n[\s\S]*?^[ \t]*\x60{3,}[ \t]*$", re.MULTILINE)


def markdown_files() -> list[Path]:
    files: list[Path] = []
    for root in SCAN_ROOTS:
        if root.is_file():
            files.append(root)
        elif root.is_dir():
            files.extend(root.rglob("*.md"))
    return sorted(set(files))


def strip_code_fences(source: str) -> str:
    return FENCE.sub("", source)


def resolve_local(source: Path, target: str) -> Path | None:
    target = target.strip()
    if not target or target.startswith("#") or target.startswith("//"):
        return None
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc:
        return None
    path = unquote(parsed.path)
    if not path:
        return None
    candidate = (ROOT / path.lstrip("/")) if path.startswith("/") else (source.parent / path)
    return candidate.resolve()


def main() -> int:
    failures: list[tuple[Path, str]] = []
    checked = 0
    for source in markdown_files():
        text = strip_code_fences(source.read_text(encoding="utf-8"))
        for match in LINK.finditer(text):
            target = match.group(1) or match.group(2) or ""
            resolved = resolve_local(source, target)
            if resolved is None:
                continue
            checked += 1
            if not resolved.exists():
                failures.append((source.relative_to(ROOT), target))
                print(f"FAIL {source.relative_to(ROOT)} -> {target}")
    print(f"\nChecked {checked} local Markdown links; broken links: {len(failures)}.")
    if failures:
        return 1
    print("PASS: all checked local Markdown links resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
