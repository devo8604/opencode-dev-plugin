---
name: security
description: Use for auth, secrets, untrusted input, APIs, data access, files, commands, containers, IAM, networks, infrastructure, or dependency controls.
---

# Security overlay

Identify assets, trust boundaries, attacker-controlled inputs, privileges, and
sensitive sinks. Trace concrete paths; do not report keyword matches or generic
best practices as findings.

Check relevant items: authentication, authorization and tenancy; validation and
injection; command/file/path handling; deserialization; secrets and logs;
cryptography and key handling; SSRF and network egress; database queries and
transactions; dependency and CI integrity; container privilege; IAM scope;
resource exhaustion; audit and failure behavior.

For a change, verify normal, malformed, unauthorized, boundary, and failure
cases. Prefer root-cause fixes that preserve interfaces. Use a fresh read-only
review for high-impact or unclear paths. Never access secrets, exploit live
systems, or claim compliance. Output concrete path, impact, evidence, fix, test,
and residual risk.
