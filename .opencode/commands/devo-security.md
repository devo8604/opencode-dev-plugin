---
description: Run a bounded evidence-driven security audit in standard or deep mode.
agent: coordinator
subtask: false
---
Load the security skill and remain read-only for code, configuration, and
infrastructure. Writing the required root `SECURITY.md` audit artifact is the
only default mutation. Parse the request as:

- `standard` (default): one bounded discovery and validation pass.
- `deep`: three bounded discovery lenses, then one consolidated validation pass.

Treat `deep` as a mode only when the user explicitly requests it. Do not spawn
agents, recurse, or create issues. Complete and persist the audit before editing
implementation files. Then automatically transition eligible validated findings
into the same bounded workflow used by `/devo-implement`.

Execute the skill phases in order: scope/policy, language and version detection,
current guidance selection, threat model, discovery, validation, attack-path
analysis, report. Load `research-current-docs`; never choose guide versions from
memory. Separate candidates from validated findings. Report only findings with
repository evidence and a concrete failure path. Include reviewed scope and
limitations even when no findings survive.

After analysis, call `devo_security_report` once with a stable Audit ID and the
complete report. The report MUST contain headings named Scope, Guidance
evidence, Threat model, Validated findings, Rejected candidates, Remediation
plan, Implementation handoff, and Limitations. Guidance evidence records
detected language/runtime, primary source, displayed guide version/date,
retrieval date, and applicability. For each validated finding, the handoff must
include stable finding ID, acceptance criteria, likely files, verification,
constraints, and initial status `pending` or `blocked`.
The remediation plan must map each validated finding ID to priority, bounded
implementation steps, verification, dependencies, and residual risk. When no
findings survive, write `None` under findings and remediation rather than
inventing work. Preserve all existing SECURITY.md content outside the audit's
identity markers. Report the artifact path in the final response.

After that first report write, load `core-workflow` and `tdd` and consume the
Implementation handoff as if `/devo-implement` had received it. Create or update
a content-identified `PLAN.md` with one bounded item per eligible finding,
preserving the `SEC-*` ID. Reconcile native todos, then process one finding at a
time. Call `devo_project_readiness` first; repair verification infrastructure
before security code. Then inspect, write a focused regression test for executable behavior, prove
RED, make the minimum fix, recheck, inspect the diff, call
`devo_plan_complete`, and continue to the next eligible security item.

Automatically skip and mark `blocked` any remediation requiring credentials,
secret rotation, external or production mutation, destructive data migration,
an unapproved breaking contract, unavailable dependency evidence, or a material
design choice. Do not weaken tests or security controls to obtain GREEN. After
each attempt, call `devo_security_report` again with the same Audit ID and full
report, updating that finding to `resolved`, `failed`, or `blocked` with actual
test evidence. Stop after all eligible findings are resolved or concretely
blocked; do not rediscover findings during remediation.

Scope: $ARGUMENTS
