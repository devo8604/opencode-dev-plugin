---
name: research-current-docs
description: Use when a decision depends on version, release, Region, partition, service availability, or changing external behavior.
---

# Research current docs

## Version gate

1. Inspect manifests, lockfiles, runtime files, the plan, and user constraints.
   An existing pin or explicit plan version is the target. Do not replace it
   with a newer version unless the task explicitly includes an upgrade.
2. For a new dependency with no specified version, use official release and
   support-policy sources to select the newest compatible stable release.
   Prefer an officially designated LTS line when the product offers one and the
   project favors long support. Exclude preview, beta, RC, nightly, and EOL
   releases unless explicitly requested.
3. Resolve compatibility against the project's actual runtime, platform,
   framework, peer dependencies, and supported-version policy. "Latest" alone
   is not enough.
4. Fetch official documentation for the resolved exact version or release
   line. For a pinned older version, never substitute current/latest docs.
   Check release notes or migration guidance when behavior changed nearby.
5. Record a compact evidence entry in the plan or handoff:

   ```yaml
   dependency: product
   target: exact version or supported release line
   selection: pinned | stable | lts
   project_evidence: manifest, lockfile, plan, or user constraint
   source: official URL and section
   retrieved: YYYY-MM-DD
   compatibility: concise rationale
   confidence: verified | inferred | unresolved
   ```

6. Recheck after the target, runtime, Region, partition, or configuration
   changes. Search only for claims that affect the decision.

Training memory and search snippets may suggest where to look but are never
evidence. Stop dependent planning or implementation when a required version or
compatibility claim is stale, mismatched, conflicting, inferred, or unresolved.
