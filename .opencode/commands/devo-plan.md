---
description: Inspect a project and create a bounded implementation plan in OpenCode's native todo list.
agent: coordinator
subtask: false
---
Use the architecture and core-workflow skills when relevant. Inspect enough of
the repository to ground the design. Create a complete milestone-level plan,
but expand only the first milestone into 2–4 small, verifiable todo items.

Use OpenCode's native todo list. Keep all implementation items pending; do not
edit implementation files or begin the first item. Each item must name its
outcome and verification condition. Report architecture decisions, risks,
dependencies, and the recommended first item.

Create or update root `PLAN.md` as the durable source of planning state. Trust
it only when its content contains `<!-- devo-plan-schema: 1 -->` and a nonempty
`Plan ID`; filename alone is not identity. Preserve its Plan ID. Record goal,
decisions, dependency evidence, milestones, acceptance, verification, delivery
mode, and current state. Reconcile native todos from the current milestone.
Never erase user-authored content or mark implementation complete.
Every item MUST use `- [ ] [stable-id] Title` plus Acceptance, Verification,
Delivery, Evidence, and Blocked fields. After writing the plan, call
`devo_plan_state`; if valid, replace native todos exactly with its `todos`
payload. Do not merge or preserve todos from an older session. Use this exact
shape (field bullets are preferred, but the parser also accepts indented fields
without bullets):

```text
### M1 — Milestone
- [ ] [M1-01] Bounded outcome
  - Acceptance: Observable result.
  - Verification: Exact test or check.
  - Delivery: TDD
  - Evidence: Not run.
  - Blocked: No.
```

Delivery is `TDD` for testable code and `direct` for other work. If validation
fails, make one repair from the returned `format_example`, validate once more,
then stop and report any remaining error. Never repeat an unchanged rewrite.

For every version-sensitive dependency, load `research-current-docs`. Preserve
explicit and repository pins and use exact-version documentation. For a new
unversioned dependency, verify the newest compatible stable or appropriate
official LTS release. Include compact version/source/compatibility evidence in
the plan. Do not leave version selection to implementation-time memory.

Mark executable-behavior items for TDD delivery by default. Do not prescribe
TDD for documentation, prose, formatting-only work, or non-code configuration.
When a code item cannot have a meaningful automated test, record the reason and
the alternative verification in that item.

Request: $ARGUMENTS
