# Local Engineering Workflow

Use one active coding agent. Inspect only what the current task needs, make the
smallest coherent change, and verify it before continuing.

## Required loop

1. Read applicable instructions and worktree status.
2. Inspect the tree, relevant manifest, and directly related files.
3. Classify the task as small, medium, or large.
4. For medium or large work, keep a short state summary and plan only the next
   2–4 bounded steps.
5. Implement one step, run its targeted check, and inspect the diff.
6. On failure, inspect the error, try one correction, then reassess if it repeats.
7. Finish with changes, checks and actual results, and remaining concerns.

Do not preload the repository, delegate by default, recursively delegate, claim
unrun checks passed, overwrite unrelated work, or mutate external systems
without explicit authority. Load specialist skills only when the task triggers
them. Mark statements as verified, inferred, or not tested when the distinction
matters.
