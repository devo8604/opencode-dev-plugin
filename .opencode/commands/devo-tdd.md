---
description: Implement one code behavior with enforced tester/coder ownership and a strict RED-GREEN-RECHECK cycle.
agent: coordinator
subtask: false
---
Use the tdd and core-workflow skills. Apply TDD only to executable code, never
to documentation or prose.

If a native plan exists, select its next pending executable-behavior item and
use that item's acceptance and verification criteria. Keep the plan item in
progress during the cycle and complete it only after RECHECK passes. If no plan
exists, treat the request as the single behavior; do not create a broad plan.

When root `PLAN.md` has the Devo schema marker and a Plan ID, it is the durable
plan. Reconcile native todos from its current milestone. After RECHECK, record
RED, GREEN, regression, and integrity-review evidence under the item, check off
only that item, and update current state. Preserve the Plan ID. Filename alone
does not establish plan identity.

Keep the selected stable plan item as the single in-progress native todo; RED,
GREEN, and RECHECK are evidence stages under that item, not separate todos.
Delegate test authoring to `tdd-tester`; run and validate the focused RED yourself; delegate
the minimum production change to `tdd-coder`; rerun the same test; run nearby
regressions; inspect the diff; then ask the tester for a read-only integrity
review. Tester and coder communicate only through your structured handoffs.

Complete one behavior cycle and stop unless the user explicitly asks for more.

Request: $ARGUMENTS
