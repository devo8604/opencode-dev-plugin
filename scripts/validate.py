#!/usr/bin/env python3
"""Validate the local-agent layout and required workflow structure."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def main() -> int:
    errors: list[str] = []
    config = json.loads((ROOT / "opencode.json").read_text(encoding="utf-8"))
    agents = sorted((ROOT / ".opencode/agents").glob("*.md"))
    commands = sorted((ROOT / ".opencode/commands").glob("*.md"))
    skills = sorted((ROOT / ".opencode/skills").glob("*/SKILL.md"))

    if config.get("default_agent") != "coordinator":
        fail(errors, "default_agent must be coordinator")
    if config.get("permission", {}).get("task") != "deny":
        fail(errors, "global task delegation must default to deny")
    groups = {"agents": agents, "skills": skills, "commands": commands}
    measured: dict[str, object] = {}
    for name, paths in groups.items():
        measured[name] = {"count": len(paths), "files": [str(path.relative_to(ROOT)) for path in paths]}

    for path in agents + commands + skills:
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n") or text.count("---") < 2:
            fail(errors, f"missing frontmatter: {path.relative_to(ROOT)}")
    for path in skills:
        expected = path.parent.name
        if f"name: {expected}" not in path.read_text(encoding="utf-8"):
            fail(errors, f"skill name does not match directory: {expected}")

    required = ["CURRENT_ARCHITECTURE.md", "LOCAL_AGENT_ARCHITECTURE.md", "MIGRATION_PLAN.md", "README.md", "scripts/bootstrap.py", "src/index.js"]
    for name in required:
        if not (ROOT / name).is_file():
            fail(errors, f"missing required document: {name}")

    result = {"status": "failed" if errors else "passed", "errors": errors, "measured": measured}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
