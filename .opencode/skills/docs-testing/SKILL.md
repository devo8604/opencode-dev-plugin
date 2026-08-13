---
name: docs-testing
description: Use for tests, fixtures, documentation, examples, public interfaces, or verification design.
---

# Documentation and testing overlay

Test observable behavior at the narrowest useful boundary. A regression check
must fail for the missing behavior, not because setup is broken. Keep fixtures
small and deterministic. Run focused checks before adjacent or broad suites;
never claim a skipped check passed.

For public behavior, update the nearest user or developer guide and example.
Verify commands, paths, config names, results, errors, and recovery against code
or tests. Use plain concise prose and portable paths. Do not invent guarantees,
performance results, compliance status, or supported versions. Report what is
verified, inferred, and not tested.
