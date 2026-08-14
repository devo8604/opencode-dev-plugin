---
name: core-workflow
description: Use for coding changes that need incremental discovery, task sizing, bounded implementation, tests, and evidence.
---

# Core workflow

## Input

User request, repository guidance, worktree state, and acceptance criteria.

## Steps

1. **Discover.** Read the tree, applicable `AGENTS.md`, relevant manifest, and
   files named by the request or search. Follow imports or callers only when
   evidence requires it. Do not scan the whole repository by default.
2. **Size.** Small: 1–2 files and obvious behavior. Medium: several files in one
   subsystem. Large: cross-system, risky, unclear, or architectural.
3. **Check readiness.** Call `devo_project_readiness`. Fix missing test scripts,
   compiler/test configuration, or an unrunnable verification command before
   feature work. Record missing Git and container drift as risks.
4. **Resolve dependencies.** Before planning or editing a version-sensitive
   dependency, load `research-current-docs`. Preserve repository/user/plan
   pins. For an unversioned new dependency, verify the newest compatible stable
   or appropriate official LTS release and its version-matched docs. Record the
   source and rationale; do not use training memory as evidence.
5. **Plan small.** Skip a formal plan for small work. For medium or large work,
   record goal, likely files, 2–4 next steps, verification, and risks. Split
   large work into small units.
6. **Track.** Put those bounded steps in OpenCode's native todo list. Keep one
   item `in_progress`; leave future items `pending`; mark an item `completed`
   only after its targeted verification passes. Do not use todos for a trivial
   one-step edit or expand every future milestone at once.
7. **Implement.** Make the smallest coherent current change. Avoid unrelated
   cleanup and new dependencies unless evidence justifies them.
8. **Verify.** Run the narrowest useful test or validator through `devo_verify`.
   Inspect output and diff. Expand to adjacent checks only after the focused
   check passes. After changing a manifest, install/rebuild the affected
   environment first. For a valid durable plan, immediately call
   `devo_plan_complete` with the stable item ID and returned one-use
   `verification_id`, then refresh native todos from its
   result. Do not batch plan updates at the end of multiple items.
9. **Recover.** On failure, identify one likely cause, make one correction, and
   rerun. If the same approach fails again, revise the hypothesis or plan.
10. **Review.** For medium, large, or risk-triggering changes, review acceptance,
   diff, compatibility, error paths, and test evidence with a narrow context.

## State

Keep this concise when work spans steps:

```yaml
goal:
files: []
constraints: []
decisions: []
dependency_evidence: []
completed: []
next_step:
tests: []
risks: []
```

The native todo list is the active session view. The YAML state is an optional
compact handoff for unplanned work; it is not the durable project plan.
Reconcile state with Git and tests rather than treating bookkeeping as proof.

For planned work, root `PLAN.md` is durable state only when its contents have
the Devo plan schema marker and Plan ID. Native todos mirror only its current
milestone. Update the plan after verified work, preserve its identity, and
compress finished milestones into evidence-focused summaries.

Each item has a stable ID and structured Acceptance, Verification, Delivery,
Evidence, and Blocked fields. At command start, replace the session todo list
with the plugin-generated canonical payload. Never merge or recover state from
another session's native todos.

## Output and stop

Report changes, checks run with actual result, and remaining concerns. Label
inferred and untested claims. Stop when criteria pass or a concrete blocker
requires new authority or evidence.
