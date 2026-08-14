#!/usr/bin/env python3
"""Install the local engineering workflow into an existing project safely."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import uuid
from dataclasses import dataclass
from datetime import date
from pathlib import Path

TOOLKIT = Path(__file__).resolve().parents[1]
TOOLKIT_VERSION = "1.0.0"
RECEIPT_PATH = Path(".opencode/local-engineering-install.json")
MARKER_START = "<!-- local-engineering-workflow:start -->"
MARKER_END = "<!-- local-engineering-workflow:end -->"
GUIDANCE = """<!-- local-engineering-workflow:start -->
## Local engineering workflow

Use one active coding agent. Inspect only what the current task needs, make the
smallest coherent change, and verify it before continuing.

1. Read applicable instructions and worktree status.
2. Inspect the tree, relevant manifest, and directly related files.
3. Classify the task as small, medium, or large.
4. For medium or large work, plan only the next 2–4 bounded steps.
5. Implement one step, run its targeted check, and inspect the diff.
6. On failure, try one informed correction, then reassess if it repeats.
7. Report changes, checks and actual results, and remaining concerns.

Do not delegate by default, recursively delegate, claim unrun checks passed,
overwrite unrelated work, or mutate external systems without explicit authority.
<!-- local-engineering-workflow:end -->
"""


@dataclass(frozen=True)
class CopyAction:
    asset_id: str
    source: Path
    target: Path
    source_sha256: str
    status: str


@dataclass(frozen=True)
class RetireAction:
    asset_id: str
    target: Path
    status: str


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def managed_sources() -> list[Path]:
    roots = [TOOLKIT / ".opencode/agents", TOOLKIT / ".opencode/commands", TOOLKIT / ".opencode/skills"]
    files = [path for root in roots for path in root.rglob("*") if path.is_file()]
    files.append(TOOLKIT / "templates/work-state.yaml")
    return sorted(files)


def plan_status(project: Path) -> str:
    return "preserved" if (project / "PLAN.md").exists() else "create"


def new_plan() -> str:
    template = (TOOLKIT / "templates/PLAN.md").read_text(encoding="utf-8")
    return template.replace("PLAN_ID", f"urn:uuid:{uuid.uuid4()}").replace("YYYY-MM-DD", date.today().isoformat())


def asset_id(source: Path) -> str:
    if source == TOOLKIT / "templates/work-state.yaml":
        return "template.work-state"
    relative = source.relative_to(TOOLKIT / ".opencode")
    if relative.parts[0] == "skills":
        if len(relative.parts) == 3 and relative.name == "SKILL.md":
            return f"skill.{relative.parts[1]}"
        nested = ".".join(Path(*relative.parts[2:]).with_suffix("").parts)
        return f"skill.{relative.parts[1]}.{nested}"
    return f"{relative.parts[0][:-1]}.{source.stem}"


def target_for(source: Path, project: Path) -> Path:
    if source == TOOLKIT / "templates/work-state.yaml":
        return project / ".opencode/work-state.example.yaml"
    return project / source.relative_to(TOOLKIT)


def load_receipt(project: Path) -> dict[str, dict]:
    path = project / RECEIPT_PATH
    if not path.exists():
        return {}
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read install receipt {path}: {exc}") from exc
    assets = document.get("assets") if isinstance(document, dict) else None
    if not isinstance(assets, list):
        raise ValueError(f"cannot read install receipt {path}: assets must be a list")
    result: dict[str, dict] = {}
    for item in assets:
        if not isinstance(item, dict) or not isinstance(item.get("asset_id"), str):
            raise ValueError(f"cannot read install receipt {path}: invalid asset entry")
        if item["asset_id"] in result:
            raise ValueError(f"cannot read install receipt {path}: duplicate asset_id {item['asset_id']}")
        result[item["asset_id"]] = item
    return result


def plan_copies(project: Path, force: bool) -> tuple[list[CopyAction], list[Path]]:
    actions: list[CopyAction] = []
    conflicts: list[Path] = []
    receipt = load_receipt(project)
    for source in managed_sources():
        target = target_for(source, project)
        identity = asset_id(source)
        source_hash = digest(source)
        previous = receipt.get(identity)
        if not target.exists():
            status = "create"
        elif not target.is_file():
            status = "conflict"
        elif source_hash == digest(target):
            status = "unchanged"
        elif (
            previous
            and previous.get("path") == str(target.relative_to(project))
            and previous.get("installed_sha256") == digest(target)
        ):
            status = "upgrade"
        elif force:
            status = "replace"
        else:
            status = "conflict"
        actions.append(CopyAction(identity, source, target, source_hash, status))
        if status == "conflict":
            conflicts.append(target)
    return actions, conflicts


def plan_retirements(project: Path, actions: list[CopyAction]) -> list[RetireAction]:
    current = {item.asset_id for item in actions}
    retired: list[RetireAction] = []
    for identity, previous in load_receipt(project).items():
        if identity in current:
            continue
        raw_path = previous.get("path")
        if not isinstance(raw_path, str):
            raise ValueError(f"cannot retire {identity}: receipt path is invalid")
        relative = Path(raw_path)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"cannot retire {identity}: receipt path escapes project")
        target = project / relative
        if not target.exists():
            status = "absent"
        elif target.is_file() and previous.get("installed_sha256") == digest(target):
            status = "remove"
        else:
            status = "preserve-modified"
        retired.append(RetireAction(identity, target, status))
    return retired


def receipt_document(project: Path, actions: list[CopyAction]) -> str:
    assets = []
    for item in actions:
        assets.append(
            {
                "asset_id": item.asset_id,
                "path": str(item.target.relative_to(project)),
                "source_sha256": item.source_sha256,
                "installed_sha256": digest(item.target),
            }
        )
    return json.dumps({"schema_version": 1, "toolkit_version": TOOLKIT_VERSION, "assets": assets}, indent=2) + "\n"


def merge_config(project: Path) -> tuple[str, str]:
    path = project / "opencode.json"
    if path.exists():
        try:
            config = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"cannot merge {path}: {exc}") from exc
        if not isinstance(config, dict):
            raise ValueError(f"cannot merge {path}: root must be an object")
    else:
        config = {"$schema": "https://opencode.ai/config.json"}
    config.setdefault("default_agent", "coordinator")
    permissions = config.setdefault("permission", {})
    if not isinstance(permissions, dict):
        raise ValueError(f"cannot merge {path}: permission must be an object")
    for name, value in {"task": "deny", "webfetch": "ask", "websearch": "ask", "external_directory": "ask"}.items():
        permissions.setdefault(name, value)
    rendered = json.dumps(config, indent=2, sort_keys=False) + "\n"
    current = path.read_text(encoding="utf-8") if path.exists() else ""
    return ("unchanged" if current == rendered else "update"), rendered


def merge_guidance(project: Path) -> tuple[str, str]:
    path = project / "AGENTS.md"
    current = path.read_text(encoding="utf-8") if path.exists() else ""
    if MARKER_START in current or MARKER_END in current:
        if current.count(MARKER_START) != 1 or current.count(MARKER_END) != 1:
            raise ValueError(f"cannot merge {path}: malformed workflow markers")
        before, rest = current.split(MARKER_START, 1)
        _, after = rest.split(MARKER_END, 1)
        rendered = before.rstrip() + "\n\n" + GUIDANCE.rstrip() + after
        rendered = rendered.rstrip() + "\n"
    elif current:
        rendered = current.rstrip() + "\n\n" + GUIDANCE
    else:
        rendered = "# Repository guidance\n\n" + GUIDANCE
    return ("unchanged" if current == rendered else "update"), rendered


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp-local-engineering")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="existing project directory")
    parser.add_argument("--dry-run", action="store_true", help="show actions without writing")
    parser.add_argument("--force", action="store_true", help="replace conflicting managed workflow assets")
    args = parser.parse_args()
    project = args.project.expanduser().resolve()
    if not project.is_dir():
        print(json.dumps({"status": "invalid", "error": f"project directory does not exist: {project}"}))
        return 2
    if project == TOOLKIT:
        print(json.dumps({"status": "invalid", "error": "source and target project are the same"}))
        return 2

    try:
        actions, conflicts = plan_copies(project, args.force)
        retirements = plan_retirements(project, actions)
        config_status, config_text = merge_config(project)
        guidance_status, guidance_text = merge_guidance(project)
        durable_plan_status = plan_status(project)
    except ValueError as exc:
        print(json.dumps({"status": "invalid", "error": str(exc)}))
        return 2

    report = {
        "status": "conflict" if conflicts else ("dry-run" if args.dry_run else "installed"),
        "project": str(project),
        "assets": [
            {
                "asset_id": item.asset_id,
                "path": str(item.target.relative_to(project)),
                "source_sha256": item.source_sha256,
                "action": item.status,
            }
            for item in actions
        ],
        "retired_assets": [
            {"asset_id": item.asset_id, "path": str(item.target.relative_to(project)), "action": item.status}
            for item in retirements
        ],
        "config": config_status,
        "guidance": guidance_status,
        "plan": durable_plan_status,
        "conflicts": [str(path.relative_to(project)) for path in conflicts],
    }
    if conflicts:
        report["recovery"] = "Review conflicts, then rerun with --force only if replacement is intended."
        print(json.dumps(report, indent=2))
        return 2
    if args.dry_run:
        print(json.dumps(report, indent=2))
        return 0

    for item in actions:
        if item.status in {"create", "upgrade", "replace"}:
            item.target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(item.source, item.target)
    for item in retirements:
        if item.status == "remove":
            item.target.unlink()
    if config_status == "update":
        write_text(project / "opencode.json", config_text)
    if guidance_status == "update":
        write_text(project / "AGENTS.md", guidance_text)
    if durable_plan_status == "create":
        write_text(project / "PLAN.md", new_plan())
    write_text(project / RECEIPT_PATH, receipt_document(project, actions))
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
