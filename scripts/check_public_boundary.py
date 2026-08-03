#!/usr/bin/env python3
"""Fail closed when a candidate package contains private implementation material."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ALLOWED_ROOTS = {
    ".agents",
    ".claude-plugin",
    ".github",
    ".gitignore",
    "AGENTS.md",
    "LICENSE",
    "Makefile",
    "README.md",
    "SECURITY.md",
    "docs",
    "plugins",
    "pyproject.toml",
    "scripts",
    "skills",
    "starter",
    "tests",
}

FORBIDDEN_TEXT = {
    "/api/v1/admin",
    "/api/v1/reviewer",
    "admin_token",
    "assigned_reviewer",
    "clarity-people",
    "database_url",
    "eskom",
    "find_reference_allocation",
    "generate_hidden_scenarios",
    "hidden_mean_efficiency",
    "hidden_worst_efficiency",
    "outcome_reason",
    "private_evaluator_result",
    "reference_allocation",
    "reference_score",
    "reviewerassignmentrequest",
    "reviewerdecisionrequest",
    "reviewernoterequest",
    "scenario_secret",
    "score_weights_json",
    "service/app",
    "www.energygroup.ai",
    "apply.energygroup.ai",
}

EXPECTED_API_PATHS = {
    "/api/v1/auth/email/start",
    "/api/v1/auth/email/verify",
    "/api/v1/challenges",
    "/api/v1/challenges/{challenge_id}",
    "/api/v1/challenges/{challenge_id}/evaluate",
    "/api/v1/challenges/{challenge_id}/submit",
    "/healthz",
}


def scan_public_repo(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    actual_roots = {
        path.name
        for path in root.iterdir()
        if path.name not in {".git", ".pytest_cache", ".ruff_cache", ".venv", "__pycache__"}
    }
    unexpected = sorted(actual_roots - ALLOWED_ROOTS)
    missing = sorted(ALLOWED_ROOTS - actual_roots)
    if unexpected:
        errors.append("unexpected top-level paths: " + ", ".join(unexpected))
    if missing:
        errors.append("missing top-level paths: " + ", ".join(missing))

    for path in root.rglob("*"):
        if any(
            part in {".git", ".pytest_cache", ".ruff_cache", ".venv", "__pycache__"}
            for part in path.parts
        ):
            continue
        if path.is_symlink():
            resolved = path.resolve()
            if root != resolved and root not in resolved.parents:
                errors.append(f"symlink escapes public repository: {path.relative_to(root)}")
            continue
        if not path.is_file():
            continue
        if path.relative_to(root) == Path("scripts/check_public_boundary.py"):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        lowered = text.lower()
        for forbidden in FORBIDDEN_TEXT:
            if forbidden.lower() in lowered:
                errors.append(f"forbidden text {forbidden!r} in {path.relative_to(root)}")

    contract = root / "docs/openapi/watt-the-farm-openapi.json"
    if not contract.is_file():
        errors.append("candidate OpenAPI contract is missing")
    else:
        try:
            schema = json.loads(contract.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"candidate OpenAPI contract is invalid JSON: {exc}")
        else:
            paths = set(schema.get("paths", {}))
            if paths != EXPECTED_API_PATHS:
                errors.append(
                    "candidate OpenAPI paths differ: "
                    f"expected {sorted(EXPECTED_API_PATHS)}, received {sorted(paths)}"
                )

    plugin = root / "plugins/apply-to-egai/.codex-plugin/plugin.json"
    if plugin.is_file():
        metadata = json.loads(plugin.read_text(encoding="utf-8"))
        expected_repo = "https://github.com/energygroupai/apply-to-egai"
        if metadata.get("repository") != expected_repo:
            errors.append("plugin repository URL does not point to the public repository")
    else:
        errors.append("Codex plugin manifest is missing")
    return errors


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    errors = scan_public_repo(root)
    if errors:
        for error in errors:
            print(f"public-boundary: {error}", file=sys.stderr)
        return 1
    print("Public candidate package boundary is clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
