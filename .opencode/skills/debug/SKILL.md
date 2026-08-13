---
name: debug
description: Use for failing tests, intermittent behavior, unclear errors, or root-cause investigation.
---

# Debug

## Steps

1. Capture exact command, symptom, expected behavior, environment, and last
   known good state.
2. Reproduce with the smallest safe command. A setup failure is not the product
   failure.
3. Trace one request or data path. Form at most three ranked hypotheses.
4. Run one discriminating check for the top hypothesis. Record evidence.
5. Revise; do not repeat the same failed approach more than once.
6. Identify root cause, affected boundary, and smallest safe fix.
7. Edit only when the request authorizes a fix. Then rerun the original
   reproduction and relevant regression checks.

## Output and stop

Return symptom, root cause with evidence, commands/results, fix or recommendation,
and uncertainty. Stop on proven cause, missing reproduction data, unsafe access,
or two failed attempts using the same approach.
