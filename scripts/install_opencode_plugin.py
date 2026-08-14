#!/usr/bin/env python3
"""Install a portable OpenCode 1.x global-plugin shim safely."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "src/index.js"


def content() -> str:
    return (
        "// devo-opencode-plugin-shim: 1\n"
        f'export {{ default }} from {json.dumps(ENTRY.as_uri())};\n'
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config-dir", type=Path, default=Path.home() / ".config/opencode")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    target = args.config_dir.expanduser().resolve() / "plugins/devo-plugin.js"
    desired = content()
    dependency = ROOT / "node_modules/@opencode-ai/plugin/package.json"
    if not dependency.is_file():
        print(json.dumps({"status": "blocked", "error": f"missing dependency: {dependency}; run npm install in {ROOT}"}, indent=2))
        return 2

    if not target.exists():
        action = "create"
    elif target.is_file() and target.read_text(encoding="utf-8") == desired:
        action = "unchanged"
    elif args.force:
        action = "replace"
    else:
        action = "conflict"

    report = {
        "status": "dry-run" if args.dry_run else "installed",
        "opencode_line": "1.x",
        "source": str(ENTRY),
        "target": str(target),
        "action": action,
        "sha256": hashlib.sha256(desired.encode()).hexdigest(),
        "next": "restart OpenCode and run /devo-plugin-help",
    }
    if action == "conflict":
        report["status"] = "blocked"
        report["error"] = "target exists with different content; inspect it before using --force"
        print(json.dumps(report, indent=2))
        return 2
    if not args.dry_run and action in {"create", "replace"}:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(desired, encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
