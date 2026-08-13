---
name: aws-govcloud
description: Use for AWS architecture, IAM, infrastructure, or deployments, especially GovCloud partition-sensitive work.
---

# AWS and GovCloud overlay

1. Identify commercial AWS (`aws`) or GovCloud (`aws-us-gov`), target account
   boundary, and Region. Do not infer them from a service name.
2. For material decisions, verify current service/feature availability, Region
   support, ARN partition, endpoints, principals, cross-partition limits, and
   FIPS needs from official target-matched AWS documentation.
3. Check least privilege, encryption and keys, network paths, secrets, logs,
   backups, failure recovery, quotas, cost, and drift.
4. Prefer reviewable infrastructure as code and reversible changes. Validate or
   plan locally before any apply.

GovCloud selection alone does not prove compliance. Never create, update, or
delete cloud resources, credentials, keys, accounts, or deployments without
explicit authority for that action.
