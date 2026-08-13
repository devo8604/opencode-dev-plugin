---
description: Safely bootstrap the local engineering workflow into another project.
agent: coordinator
subtask: false
---
Use the bootstrap-project skill and `devo_bootstrap_project`; never search for
or invoke `scripts/bootstrap.py` yourself. The tool already knows the toolkit
location and defaults to the active OpenCode project.

Call it first with `action: preview`. Inspect the structured report. If there
are no conflicts, call it again with `action: install` and the same target.
Never use `force: true` without explicit approval for the reported conflicts.

Target and options: $ARGUMENTS
