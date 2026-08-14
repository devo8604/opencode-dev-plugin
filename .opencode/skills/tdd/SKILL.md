---
name: tdd
description: Use for code behavior that should be delivered through a strict tester-authored RED, coder-authored GREEN, and regression recheck.
---

# TDD

Use only for executable code behavior. Do not create tests for documentation,
prose, examples, formatting-only docs, or other non-code artifacts.

## Cycle

1. If a native plan exists, coordinator selects the next pending code-behavior
   item and preserves its acceptance criteria. Otherwise use the requested
   single behavior. Resolve required dependency-version evidence through
   `core-workflow` before writing a test.
2. Coordinator calls `devo_project_readiness`, repairs any missing test runner
   or configuration, inspects the behavior, and finds the focused test command. Keep
   the selected stable plan item as the single in-progress native todo. Track
   `RED`, `GREEN`, and `RECHECK` as evidence stages, not separate todos.
3. Send the tester only the behavior, criteria, relevant code, and test
   conventions. The tester writes one focused code test and returns a handoff.
4. Coordinator runs that exact test. Valid RED is a failure caused by the
   missing behavior. Setup, syntax, import, environment, and unrelated failures
   are invalid; return them to the tester for one correction.
5. Send the coder the unchanged test, exact RED output, and relevant production
   code. The coder writes the minimum production change.
6. Coordinator reruns the same test through `devo_verify`. If it fails, send the output to the coder
   for one correction; do not let the coder change the test.
7. Coordinator runs nearby regression checks and inspects the diff.
8. Tester reviews test integrity and results. It may change tests only if the
   original test is demonstrably invalid, which starts a new RED cycle.
9. After RECHECK passes, call `devo_plan_complete` with the stable item ID and
   the successful one-use `verification_id`. Refresh native todos from its result. Leave
   the next item pending and stop unless the user explicitly requested
   continuation.

## Ownership

The plugin enforces path separation. Tester writes recognized code-test paths;
coder writes non-test paths. Both lack shell and delegation permissions. They
communicate only through structured coordinator handoffs.

## Stop

Complete after RED, GREEN, and RECHECK evidence for one behavior. Stop when the
task is not code, no meaningful automated test exists, the failure is invalid
twice, or passing requires an unapproved contract change.
