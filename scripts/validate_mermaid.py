#!/usr/bin/env python3
"""Extract Mermaid fences and validate each diagram using Mermaid CLI (mmdc)."""
from __future__ import annotations
import argparse, re, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOTS = [ROOT / "docs", ROOT / "examples"]
FENCE = re.compile(r"^[ \t]*\x60{3,}mermaid[^\n]*\n([\s\S]*?)^[ \t]*\x60{3,}[ \t]*$", re.MULTILINE | re.IGNORECASE)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--roots", nargs="*", default=[str(p) for p in DEFAULT_ROOTS])
    parser.add_argument("--mmdc", default="mmdc")
    args = parser.parse_args()
    sources = []
    for root in map(Path, args.roots):
        if root.is_file():
            sources.append(root)
        elif root.exists():
            sources.extend(sorted(root.rglob("*.md")))
    diagrams = []
    for path in sources:
        text = path.read_text(encoding="utf-8")
        for index, match in enumerate(FENCE.finditer(text), 1):
            diagrams.append((path, index, match.group(1).strip() + "\n"))
    if not diagrams:
        print("No Mermaid fenced blocks found.")
        return 0
    failures = []
    with tempfile.TemporaryDirectory(prefix="mermaid-check-") as tmp:
        temp = Path(tmp)
        puppeteer_config = temp / "puppeteer-config.json"
        puppeteer_config.write_text('{"args":["--no-sandbox"]}\\n', encoding="utf-8")
        for number, (source, index, diagram) in enumerate(diagrams, 1):
            input_path = temp / f"diagram-{number}.mmd"
            output_path = temp / f"diagram-{number}.svg"
            input_path.write_text(diagram, encoding="utf-8")
            result = subprocess.run(
                [args.mmdc, "-i", str(input_path), "-o", str(output_path), "-q", "-p", str(puppeteer_config)],
                capture_output=True, text=True
            )
            label = f"{source.relative_to(ROOT) if source.is_relative_to(ROOT) else source}#{index}"
            if result.returncode == 0 and output_path.exists() and output_path.stat().st_size:
                print(f"PASS {label}")
            else:
                detail = (result.stderr or result.stdout).strip()[-1600:]
                failures.append((label, detail))
                print(f"FAIL {label}\n{detail}")
    print(f"\nValidated {len(diagrams)} Mermaid diagrams; failures: {len(failures)}.")
    return 1 if failures else 0

if __name__ == "__main__":
    raise SystemExit(main())
