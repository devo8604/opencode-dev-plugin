---
name: security
description: Use for bounded read-only security audits or security-sensitive work involving authentication, authorization, secrets, untrusted input, APIs, data access, files, commands, containers, IAM, networks, infrastructure, dependencies, or CI controls.
---

# Security audit

Remain read-only for code, configuration, and infrastructure. The audit may
write its required marked report to root `SECURITY.md`. Never access secrets,
exploit live systems, claim compliance, or convert missing best practices into
vulnerabilities without a failure path.

## Input

Scope, mode (`standard` by default or explicit `deep`), repository guidance,
`SECURITY.md` when present, relevant code/configuration, and available tests.

## Phases

1. **Scope and policy.** State included paths/components, excluded areas,
   assumptions, and audit mode. Read repository security guidance. If scope is
   unclear, choose the smallest useful scope and disclose it.
2. **Select guidance.** Inspect manifests, lockfiles, toolchain files, and CI to
   identify only the languages, frameworks, and pinned runtime versions in
   scope. Load `research-current-docs`, then read
   [language guide routing](references/language-guides.md). Fetch only applicable
   current primary sources and exact-version runtime documentation. Record the
   source, displayed version/date, retrieval date, and applicability. Mark
   unavailable or mismatched guidance unresolved; never rely on model memory.
3. **Threat model.** Identify protected assets, attacker capabilities, entry
   points, trust boundaries, privileges, and sensitive sinks. Keep this to the
   facts needed to guide discovery.
4. **Discover candidates.** Trace attacker-controlled data and privileges
   through reachable code. Check only relevant categories: authentication,
   authorization/tenancy, injection, command/file/path handling,
   deserialization, secrets/logging, cryptography, SSRF/egress, database access,
   dependencies/CI, containers, IAM/infrastructure, resource exhaustion, and
   audit/failure behavior.
5. **Validate skeptically.** For each candidate, prove reachability, missing or
   bypassable protection, realistic attacker prerequisites, and security
   impact. Search for callers, guards, configuration, and tests that may refute
   it. Mark unsupported or duplicate candidates rejected; do not report them as
   findings.
6. **Analyze attack path.** For each surviving finding, record source,
   transformations/guards, sink, required conditions, impact, and blast radius.
   Assign severity only after likelihood and impact are supported. Use
   confidence `high`, `medium`, or `low`.
7. **Report.** Lead with validated findings ordered by severity. If none
   survive, say so explicitly without claiming the system is secure. Build a
   remediation plan mapping each finding ID to priority, bounded steps,
   dependencies, verification, and residual risk. Map findings to guide rule IDs
   and CWE only when evidence supports the mapping.
8. **Persist.** Call `devo_security_report` with a stable Audit ID. Write
   required headings: Scope, Guidance evidence, Threat model, Validated
   findings, Rejected candidates, Remediation plan, Implementation handoff, and
   Limitations. Give every finding handoff acceptance, likely files,
   verification, constraints, and status. Preserve existing policy and user
   content outside the tool-managed audit markers.
9. **Remediate automatically.** After persisting the completed audit, load
   `core-workflow` and `tdd`. Add eligible finding IDs to content-identified
   `PLAN.md`, then execute them one at a time using the `/devo-implement`
   inspect, RED, minimum GREEN, RECHECK, diff, and plan-completion contract.
   Never return to discovery during this phase.
10. **Checkpoint.** After each attempted finding, update the same Audit ID in
    `SECURITY.md` with status `resolved`, `failed`, or `blocked` and actual test
    evidence. Preserve unresolved remediation instructions for a later session.

## Modes

`standard`: perform one focused discovery pass and one validation pass.

`deep`: perform exactly three discovery lenses—entry points and data flow;
privilege/trust boundaries; configuration/dependencies/operations. Consolidate
and deduplicate candidates, then perform validation and attack-path analysis
once. Do not create an agent hierarchy or repeat scans until something appears.

## Finding contract

Give each validated finding a stable ID such as `SEC-001` and include:

```text
ID / title / severity / confidence
Location: file and line
Failure path: source -> missing/bypassed guard -> sink
Impact and attacker prerequisites
Repository evidence
Remediation direction and verification test
Residual uncertainty
```

Do not include rejected candidates in the main findings list. Summarize their
count and rejection reasons separately when useful.

## Stop

Do not automatically remediate work requiring credentials, secret rotation,
external or production mutation, destructive migration, an unapproved breaking
contract, unresolved dependency evidence, or a material design choice. Mark it
blocked with the missing authority or evidence.

Stop after the audit is persisted and every eligible finding is resolved or
concretely blocked. Report reviewed scope, validated findings, resolved and
blocked IDs, rejected candidate count, artifact path, verification evidence,
and limitations.
