---
name: api-data
description: Use for APIs, clients, databases, schemas, migrations, persistence, and data pipelines.
---

# API and data overlay

Establish the actual framework, public contract, persistence owner, and
migration tool. For APIs check validation, auth, errors, idempotency,
pagination, concurrency, observability, and client compatibility. For data
check constraints, indexes, transactions, scale, lifecycle, retention, lineage,
backfill, retries, and reconciliation.

Prefer additive contracts and expand/contract migrations. Make workflows
resumable and idempotent. Test normal, invalid, unauthorized, duplicate,
concurrent, and partial-failure paths when relevant. Never apply a migration or
mutate live data without explicit authority. Report rollout, verification,
rollback or forward recovery, and consumer impact.
