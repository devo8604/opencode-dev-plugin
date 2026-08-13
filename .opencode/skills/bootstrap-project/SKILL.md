---
name: bootstrap-project
description: Use to install or update this toolkit's agents, commands, skills, state template, config, and guidance in an existing project.
---

# Bootstrap project

## Input

An existing target project directory. The toolkit repository must contain
`scripts/bootstrap.py`.

## Steps

1. Run `python3 scripts/bootstrap.py <project> --dry-run` from the toolkit root.
2. Inspect the listed creates, unchanged files, config/guidance merges, and
   conflicts.
3. Check logical asset IDs and SHA-256 digests in the report. A matching path or
   filename is not proof that content is unchanged.
4. Stop on conflicts. Explain each one; do not choose replacement implicitly.
5. If the preview is safe, run `python3 scripts/bootstrap.py <project>`.
6. In the target, confirm `opencode.json`, the marked `AGENTS.md` section,
   content-identified `PLAN.md`, and `.opencode/agents`, `commands`, and `skills`
   exist. Preserve any existing `PLAN.md`; bootstrap never overwrites it.
7. Confirm `.opencode/local-engineering-install.json` records each logical asset
   ID, source digest, installed digest, and installed path.
8. Optionally run `opencode agent list` from the target to confirm discovery.

`--force` replaces only conflicting toolkit-managed assets. It still merges
project `AGENTS.md` and `opencode.json` and preserves unrelated content. Use it
only after the user approves those exact replacements.

## Output and stop

Report created, replaced, unchanged, and merged files. Stop on an invalid JSON
config, malformed guidance markers, missing target directory, or unresolved
conflict. Do not initialize Git, install dependencies, or change external
settings.
