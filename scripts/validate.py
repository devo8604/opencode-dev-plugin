#!/usr/bin/env python3
"""Validate the local-agent layout and prompt budgets with no dependencies."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORD = re.compile(r"\b[\w'-]+\b")


def words(path: Path) -> int:
    return len(WORD.findall(path.read_text(encoding="utf-8")))


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def main() -> int:
    errors: list[str] = []
    config = json.loads((ROOT / "opencode.json").read_text(encoding="utf-8"))
    budgets = json.loads((ROOT / "prompt-budgets.json").read_text(encoding="utf-8"))["limits"]
    agents = sorted((ROOT / ".opencode/agents").glob("*.md"))
    commands = sorted((ROOT / ".opencode/commands").glob("*.md"))
    skills = sorted((ROOT / ".opencode/skills").glob("*/SKILL.md"))

    if config.get("default_agent") != "coordinator":
        fail(errors, "default_agent must be coordinator")
    if config.get("permission", {}).get("task") != "deny":
        fail(errors, "global task delegation must default to deny")
    if len(agents) > budgets["agents_catalog_count"]:
        fail(errors, "too many agents")
    if len(skills) > budgets["skills_catalog_count"]:
        fail(errors, "too many skills")

    groups = {"agents": agents, "skills": skills, "commands": commands}
    measured: dict[str, object] = {}
    for name, paths in groups.items():
        counts = {str(p.relative_to(ROOT)): words(p) for p in paths}
        measured[name] = {"count": len(paths), "total_words": sum(counts.values()), "files": counts}
        total_limit = budgets[f"{name}_total_words"]
        if sum(counts.values()) > total_limit:
            fail(errors, f"{name} total exceeds {total_limit} words")
        largest_key = f"largest_{name[:-1]}_words"
        if largest_key in budgets and counts and max(counts.values()) > budgets[largest_key]:
            fail(errors, f"largest {name[:-1]} exceeds {budgets[largest_key]} words")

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
