---
name: bootstrap-project
description: Use to install or update this toolkit's agents, commands, skills, state template, config, and guidance in an existing project.
---

# Bootstrap project

## Input

An existing target project directory and the `devo_bootstrap_project` tool.

## Steps

1. Call `devo_bootstrap_project` with `action: preview`. Use `target: .` for the
   active OpenCode project; the tool resolves the toolkit script internally.
2. Inspect the listed creates, unchanged files, config/guidance merges, and
   conflicts.
3. Check logical asset IDs and SHA-256 digests in the report. A matching path or
   filename is not proof that content is unchanged.
   Review `retired_assets`: obsolete managed files are removed only when their
   current digest matches the prior install receipt. Modified obsolete files
   are preserved and reported as `preserve-modified`.
4. Stop on conflicts. Explain each one; do not choose replacement implicitly.
5. If the preview is safe, call the tool with `action: install` and the same target.
6. In the target, confirm `opencode.json`, the marked `AGENTS.md` section,
   content-identified `PLAN.md`, and `.opencode/agents`, `commands`, and `skills`
   exist. Preserve any existing `PLAN.md`; bootstrap never overwrites it.
7. Confirm `.opencode/local-engineering-install.json` records each logical asset
   ID, source digest, installed digest, and installed path.
8. Optionally run `opencode agent list` from the target to confirm discovery.

Never search the target project for `scripts/bootstrap.py`; it is intentionally
owned by the globally loaded plugin rather than copied into each project.

`--force` replaces only conflicting toolkit-managed assets. It still merges
project `AGENTS.md` and `opencode.json` and preserves unrelated content. Use it
only after the user approves those exact replacements.

## Output and stop

Report created, replaced, unchanged, and merged files. Stop on an invalid JSON
config, malformed guidance markers, missing target directory, or unresolved
conflict. Do not initialize Git, install dependencies, or change external
settings.
