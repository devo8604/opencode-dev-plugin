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
agents, recurse, edit files, create issues, or implement fixes. If the request
asks for remediation, finish the audit first and tell the user to pass selected
validated finding IDs to `/devo-implement`.

Execute the skill phases in order: scope/policy, language and version detection,
current guidance selection, threat model, discovery, validation, attack-path
analysis, report. Load `research-current-docs`; never choose guide versions from
memory. Separate candidates from validated findings. Report only findings with
repository evidence and a concrete failure path. Include reviewed scope and
limitations even when no findings survive.

After analysis, call `devo_security_report` once with a stable Audit ID and the
complete report. The report MUST contain headings named Scope, Guidance
evidence, Threat model, Validated findings, Rejected candidates, Remediation
plan, and Limitations. Guidance evidence records detected language/runtime,
primary source, displayed guide version/date, retrieval date, and applicability.
The remediation plan must map each validated finding ID to priority, bounded
implementation steps, verification, dependencies, and residual risk. When no
findings survive, write `None` under findings and remediation rather than
inventing work. Preserve all existing SECURITY.md content outside the audit's
identity markers. Report the artifact path in the final response.

Scope: $ARGUMENTS
