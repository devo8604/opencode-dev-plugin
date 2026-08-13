---
name: review
description: Use to review a diff or completed step for correctness, regression, compatibility, risk, and test quality.
---

# Review

Use a fresh narrow bundle when possible: request, acceptance criteria, base,
diff, relevant surrounding code, and test results.

Check:

- behavior matches the request and error paths are sound;
- public interfaces remain compatible or the break is approved;
- tests exercise the changed behavior and were actually run;
- security triggers receive the security checklist;
- data, concurrency, cleanup, rollback, and operability are proportionate;
- docs and examples match affected public behavior;
- unrelated changes, secrets, generated noise, and weak assertions are absent.

Report concrete findings first with severity, location, failure mode, impact,
and smallest correction. Reject style-only or speculative findings. If no
findings survive, state scope and limitations. Do not edit unless asked.
