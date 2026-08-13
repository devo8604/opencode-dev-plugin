---
description: Validate PLAN.md and refresh this session's native todo view.
agent: coordinator
subtask: false
---
Use the plugin-generated Devo plan state attached to this command. If valid,
replace the session's native todos exactly once with its canonical `todos`
payload. Report Plan ID, current milestone, completed count, next item, blocked
items, and validation warnings. Do not edit code or advance plan status.

If invalid, do not trust or merge native todos. Report each validation error and
the returned `format_example`. Do not edit or repeatedly rewrite the plan.

Request: $ARGUMENTS
