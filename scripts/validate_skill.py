#!/usr/bin/env python3
"""Portable structural check for the public skill package."""

from __future__ import annotations

import re
import sys
from pathlib import Path


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "skills/apply-to-egai")
    skill = root / "SKILL.md"
    if not skill.is_file():
        print(f"Missing {skill}", file=sys.stderr)
        return 1
    text = skill.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        print("SKILL.md needs YAML frontmatter.", file=sys.stderr)
        return 1
    frontmatter = match.group(1)
    required = {line.split(":", 1)[0].strip() for line in frontmatter.splitlines() if ":" in line}
    if not {"name", "description"}.issubset(required):
        print("Skill frontmatter needs name and description.", file=sys.stderr)
        return 1
    if "TODO" in text:
        print("Skill contains an unresolved TODO.", file=sys.stderr)
        return 1
    required_files = [
        root / "agents/openai.yaml",
        root / "scripts/wattfarm.py",
        root / "references/assessment.md",
        root / "references/cli.md",
        root / "references/privacy-and-support.md",
        root / "references/profile-review.md",
    ]
    missing = [str(path) for path in required_files if not path.is_file()]
    if missing:
        print("Missing skill files: " + ", ".join(missing), file=sys.stderr)
        return 1
    print(f"{root} is structurally valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
