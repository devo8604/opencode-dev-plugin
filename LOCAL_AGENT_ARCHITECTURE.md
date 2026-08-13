# Local Agent Architecture

## Design goal

Spend model capacity on the repository. The default path uses one coding model,
one bounded step, a small tool set, and evidence from real checks.

```text
User -> Coordinator -> inspect -> implement -> verify -> done
                         |             |
                         +-> short plan+-> fix once -> reassess
                                          |
                                          +-> fresh review (when useful)
```

## Three roles

1. **Coordinator** is the default active agent. It scopes, classifies, keeps
   compact state, executes small work directly, and stops on acceptance.
2. **Worker** is optional. It receives one independent investigation or bounded
   implementation unit. It cannot delegate.
3. **Reviewer** receives only the request, acceptance criteria, diff, relevant
   files, and test results. It is read-only and uses fresh context.

The coordinator does not build teams. Default delegation is zero; normal depth
is at most one, and only one worker is active for a coding unit.

## State machine

```text
DISCOVER -> IMPLEMENT -> VERIFY -> DONE
    |          ^           |
    v          |           v
   PLAN -------+---------- FIX
                           |
                           +-> REASSESS after the same failure repeats

VERIFY -> REVIEW -> DONE       (medium, large, or risky changes)
```

Completion conditions:

- `DISCOVER`: relevant boundary, constraints, and verification command known.
- `PLAN`: no more than the next few bounded steps are recorded.
- `IMPLEMENT`: the smallest coherent current step is complete.
- `VERIFY`: targeted checks ran and their actual results are recorded.
- `REVIEW`: acceptance, diff, risk, and test evidence were checked freshly.
- `DONE`: acceptance criteria are met or a concrete blocker is reported.

## Task sizing

| Size | Signals | Workflow |
| --- | --- | --- |
| Small | one or two files, local behavior, known check | inspect, implement, verify |
| Medium | one subsystem, several files, one design choice | inspect, plan 2–4 steps, execute and verify each, review |
| Large | cross-service, migration, sensitive boundary, unclear contract | inspect, design, split into small units, execute one unit at a time, final review |

A large request becomes small units. It never becomes one larger prompt.

## Context strategy

Start with the repository tree, applicable `AGENTS.md`, the relevant manifest,
and files named by the request or search results. Expand one dependency edge at
a time. Do not preload all docs, tests, or references.

Routine target: 8K–16K active tokens. Complex target: 16K–32K. Exceed that only
when a specific artifact requires it. After discovery, keep this state:

```yaml
goal: one sentence
files: [only active files]
constraints: [verified rules]
decisions: [choice and reason]
completed: [evidence-backed items]
next_step: one action
tests: [command and result]
risks: [open risks]
```

Replace stale detail with this summary; do not repeatedly reread the whole
conversation or repository.

## Tool policy

Default tools are list files, search, read, edit, run command/test, `git diff`,
and `git status`. Enable browser, AWS docs, MCP, database, or cloud tools only
for a task that needs them. Prefer targeted searches and file slices. Avoid
repeated full-tree scans.

## Skills and specialist overlays

Core skills are `core-workflow`, `debug`, `review`, and `research-current-docs`.
Optional overlays cover architecture, security, AWS/GovCloud, APIs/data,
containers/DevSecOps, AI/ML/MCP, and documentation/testing. An overlay is a
short checklist applied by the active agent, not a new organization member.

Security is triggered by authentication, authorization, cryptography, secrets,
untrusted input, APIs, databases, files, commands, containers, IAM, network
boundaries, infrastructure, or dependency controls. Routine changes use the
checklist; high-impact or unclear paths get fresh-context review.

AWS work must identify commercial or GovCloud partition, target Region,
service availability, and ARN/endpoint differences when relevant. Volatile
claims require current official documentation.

## Failure recovery

On failure: read the exact error, state one likely cause, make one corrective
attempt, and rerun the same check. If it fails again, stop retrying that
approach, shrink scope or revise the hypothesis, and update state. Never spawn
more agents because a tool or test failed.

## Verification and reporting

Every change ends with:

```text
Changes:
Checks run:
Result:
Remaining concerns:
```

Label evidence as verified, inferred, or not tested. Never describe an
unexecuted command as passing. Review gets a fresh, narrow bundle and reports
findings first; no finding means it states the reviewed scope and limitations.
