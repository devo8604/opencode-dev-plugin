---
name: devsecops-containers
description: Use for CI/CD, containers, builds, provenance, scanners, policy-as-code, infrastructure checks, or promotion controls.
---

# DevSecOps and containers overlay

Map build inputs, identities, runners, artifacts, registries, approvals,
environments, and rollback. Preserve existing job names and required contracts.
Prefer least privilege, pinned third-party automation, reproducible builds,
small non-root images, explicit resources, safe secret handling, immutable
artifacts, provenance, and fail-closed gates.

Use local lint, policy tests, fixture scans, dry runs, and build-only checks.
Do not weaken a gate to obtain green output. Repository edits do not authorize
publishing, deployment, promotion, runner registration, repository settings,
secret changes, Kubernetes mutation, or other external actions.
