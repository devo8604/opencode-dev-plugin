---
description: Implement a feature in bounded verified steps.
agent: coordinator
subtask: false
---
Use the core-workflow skill. Classify the task, plan only the next bounded steps,
and use OpenCode's native todo list for medium or large work. If a plan already
exists, select the next pending item instead of recreating it. Keep one item in
progress, implement only that item, verify it, then mark it complete. Stop before
starting the following item unless the user explicitly asks to continue.

When a valid root `PLAN.md` exists, use its Plan ID and current milestone as
durable state. Reconcile native todos from it before work. After verification,
check off only the completed item; record the exact command and result; update
Completed, Next, Blocked, Risks, and Updated. Never record an unrun check as
evidence. If the file lacks the schema marker or Plan ID, do not treat it as the
plan merely because it is named `PLAN.md`.
Use only the plugin-generated canonical todo payload. Do not read project state
from previous OpenCode sessions. Keep the stable item ID unchanged in PLAN.md
and native todos.

For an item that changes executable code behavior, also load `tdd` and run its
tester-owned RED, coder-owned minimum GREEN, and RECHECK cycle. Do not use TDD
for documentation, prose, formatting-only work, or non-code configuration. If
no meaningful automated test can be written, state why and use the smallest
appropriate verification instead; do not invent a ceremonial test.

Before dependency-sensitive work, confirm the plan's version evidence is still
current. If the plan pins a version, use official docs for that version. If it
does not, resolve and record the newest compatible stable or appropriate LTS
release before editing. Do not guess from training memory.

Request: $ARGUMENTS
