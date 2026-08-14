# OpenCode Local Engineering Toolkit

A small engineering workflow for OpenCode 1.18.15 and local 20B–30B models.
It uses one coordinator, bounded steps, on-demand specialist skills, targeted
tests, and optional fresh-context review. It does not install a simulated
engineering department.

## Global plugin use (OpenCode 1.18)

Install dependencies, preview the supported global-plugin shim, then install:

```bash
npm install
python3 scripts/install_opencode_plugin.py --dry-run
python3 scripts/install_opencode_plugin.py
```

The installer writes only
`~/.config/opencode/plugins/devo-plugin.js`, preserves conflicting content, and
uses an absolute module URI pointing to this clone. Remove older `file://`
entries for this repository from the `plugin` array, then restart OpenCode.

The plugin registers the coordinator, reviewer, worker, and slash commands in
every project. It preserves an existing `default_agent`; each workflow command
explicitly uses the coordinator. Start OpenCode in a new project and run:

```text
/devo-bootstrap .
```

The command performs the preview and installation from the current project.
It uses the plugin's `devo_bootstrap_project` tool, so the target project does
not need—and should not contain—a copy of `scripts/bootstrap.py`.
Project-local skills become available after bootstrap; restart OpenCode if the
current session does not refresh its skill catalog.

For an in-app overview at any time, run:

```text
/devo-plugin-help
```

## Document extraction

The plugin registers `extract_document`. When you ask OpenCode to summarize or
analyze a supported file, the coordinator can extract its text automatically:

```text
Summarize ./documents/quarterly-report.docx and list the action items.
```

Supported inputs are DOCX, XLSX, PPTX, ODT, ODS, ODP, CSV, JSON, XML/HTML,
plain text, and PDF when `pdftotext` or optional `pypdf` is available. The tool
preserves useful sheet/slide boundaries, defaults to 20,000 characters, caps a
request at 100,000 characters, and reports when output was truncated. Files
outside the active project require an external-directory permission prompt.

For planned work, use OpenCode's native todo list:

```text
/devo-plan Build a FastAPI task service with PostgreSQL, authentication, tests, and containers.
```

The command inspects and plans without implementing. It records the first
milestone as 2–4 verifiable todo items in both native todos and durable root
`PLAN.md`. The document has a schema marker and stable Plan ID; its filename
alone is not treated as identity. Then execute one item:

```text
/devo-implement Continue with the next pending todo only.
```

The coordinator keeps exactly one item in progress and completes it only after
its targeted verification passes. It records exact verification evidence and
current status in `PLAN.md`, allowing a new session to rebuild native todos.
After each planned item's verification passes, the coordinator immediately
calls `devo_plan_complete` to check off that stable ID, record actual evidence,
recompute the next item, and refresh native todos. Failed or unrun checks never
complete an item.
Trivial one-step work skips plan overhead.

Native todos are session-scoped views, not durable state. Every planned item has
a stable ID such as `M2-03`; `PLAN.md` is authoritative. At the start of a
workflow command, the plugin parses the plan and supplies the exact current-
milestone todo payload. To validate the plan and refresh a new session, run:

```text
/devo-status
```

Older free-form plans without structured item IDs are reported as invalid. Run
`/devo-plan Refresh the existing plan into the structured format without losing
completed evidence` once to migrate them. Native todo lists from older sessions
are intentionally ignored because OpenCode stores them per session.

## Test-driven development

`/devo-implement` uses TDD automatically for executable code behavior. When a
native plan exists, it selects the next pending code behavior, runs tester-owned
RED, coder-owned minimum GREEN, and RECHECK, then completes only that plan item.
Documentation, prose, and non-code configuration skip TDD. If no meaningful
automated test exists, the coordinator records why and uses an explicit
alternative check. TDD remains an internal skill and mode rather than a
separate user-facing command.

The coordinator mediates a strict cycle:

```text
tdd-tester writes focused test
  -> coordinator runs and validates RED
  -> tdd-coder writes minimum production code
  -> coordinator reruns for GREEN and regressions
  -> tester reviews test integrity
```

The tester and coder do not talk directly. They exchange narrow handoffs through
the coordinator. Both have shell and delegation disabled. The plugin rejects
tester edits outside recognized executable test paths and rejects coder edits
inside those paths. Markdown and other documentation never count as tests.

## Bootstrap a project automatically

From this toolkit directory, preview project assets directly when needed:

```bash
python3 scripts/bootstrap.py /absolute/path/to/my-project --dry-run
```

The preview lists files to create, files already current, config and guidance
merges, and conflicts. If it is safe, install:

```bash
python3 scripts/bootstrap.py /absolute/path/to/my-project
```

The bootstrapper:

- copies the coordinator, reviewer, worker, commands, and on-demand skills;
- adds `.opencode/work-state.example.yaml`;
- creates a content-identified root `PLAN.md` when absent and never overwrites
  an existing project plan;
- preserves existing `opencode.json` keys while adding missing workflow defaults;
- appends or updates a marked workflow section in `AGENTS.md`;
- identifies assets by logical ID plus SHA-256 content digest, not filename alone;
- records installed content digests in `.opencode/local-engineering-install.json`;
- skips identical files and safely upgrades files that still match their prior installed digest; and
- removes obsolete managed files only when they still match their recorded
  installed digest, preserving modified obsolete files;
- stops before any write when a managed asset conflicts.

After reviewing an exact conflict, `--force` can replace conflicting managed
assets. It does not wholesale replace `AGENTS.md` or `opencode.json`.

You can also start OpenCode in this toolkit and use:

```text
/devo-bootstrap $HOME/dev/my-project
```

The command runs the same dry-run-first workflow.

## Manual install

Copy these project assets into the repository where OpenCode will work:

```text
AGENTS.md
opencode.json
.opencode/
```

OpenCode discovers project agents, commands, and skills from `.opencode/`.
Review and merge an existing `AGENTS.md` or `opencode.json` instead of replacing
project rules. The config does not pin a model; choose the Ollama, MLX, or cloud
model available in your OpenCode setup.

The JavaScript plugin supplies deterministic bootstrap, readiness, verification,
plan-state, security-report, document-extraction, and ownership-enforcement
tools. Project-local agents, commands, and skills remain declarative and small.

## Mental model

```text
request -> inspect -> size -> change one unit -> test -> review -> done
                         ^                    |
                         +---- fix/replan ----+
```

- Small: inspect, implement, verify.
- Medium: inspect, plan 2–4 steps, verify each, review.
- Large: design, split into small units, execute units one at a time.
- Default delegation: none. A fresh reviewer is allowed; a worker requires
  confirmation and cannot delegate.

The coordinator starts with the tree, repository guidance, relevant manifest,
and directly related files. Specialist skill bodies load only when their
triggers match the task.

## Commands

### Fix a bug

```text
/devo-implement Fix the formatter dropping the final character for an empty suffix.
```

Expected output: a localized change, targeted regression check, diff review,
and actual result. If reproduction is unavailable, the agent says so.

### Implement a feature

```text
/devo-implement Add rate limiting to this FastAPI service.
```

The coordinator should classify this as medium, load API/data and security
skills, then implement and verify bounded steps.

### Plan before implementation

```text
/devo-plan Design and plan the requested service. Do not implement it yet.
```

This creates session-native todos for the current milestone. Use `/devo-implement`
in later turns to consume one pending item at a time.

### Review code

```text
/devo-review Review the current diff against the issue acceptance criteria.
```

Review is read-only unless you separately ask to address findings. It reports
concrete findings first, or scope and limitations when none survive.

### Debug failing tests

```text
/devo-debug pytest tests/integration/test_sync.py fails after the cache change.
```

Debugging establishes the exact failure, tests one hypothesis at a time, and
does not edit unless the request also asks for a fix.

### Review security

```text
/devo-security Review the upload endpoint for path traversal and authorization bugs.
```

The default standard mode performs a bounded read-only threat-model, discovery,
validation, attack-path, and reporting pass. It separates candidates from
validated findings and requires repository evidence for every reported issue.

For a broader but still bounded audit:

```text
/devo-security deep Review backend/auth and its deployment configuration.
```

Deep mode uses exactly three discovery lenses followed by one consolidated
validation pass. It does not recursively spawn specialists. Findings receive
stable IDs such as `SEC-001`; pass selected IDs to `/devo-implement` for a
separate remediation change. Every completed audit is persisted to root
`SECURITY.md` with a stable Audit ID, findings, rejected-candidate summary,
limitations, and a prioritized remediation plan. Existing policy and
user-authored content outside marked audit sections is preserved. Before
discovery, the workflow detects languages and pinned runtime versions, then
loads only applicable current primary guidance. The report records each guide's
version/date, URL, retrieval date, and applicability; supported findings may be
mapped to guide rule IDs and CWE identifiers.

After the completed audit is first written, `/devo-security` automatically
passes eligible findings through the same bounded TDD implementation workflow
as `/devo-implement`. Finding IDs become stable `PLAN.md` items, and
`SECURITY.md` is checkpointed after each attempt with `resolved`, `failed`, or
`blocked` status and actual verification evidence. Work requiring credentials,
secret rotation, external or production mutation, destructive migration,
breaking-contract approval, or a material design decision remains blocked
instead of being guessed or applied automatically.
It does not scan live targets, access secrets, or claim compliance.

### Implement for AWS GovCloud

```text
/devo-govcloud Add the S3 policy for the us-gov-west-1 deployment.
```

The workflow verifies partition, Region, ARN, endpoint, and service assumptions
when relevant. Repository edits do not authorize an AWS apply or deployment.

## Specialist skills

| Skill | Trigger |
| --- | --- |
| `architecture` | cross-boundary design, migration, large refactor |
| `security` | trust boundaries, input, auth, files, commands, IAM, infrastructure |
| `aws-govcloud` | AWS or GovCloud services and infrastructure |
| `api-data` | APIs, clients, databases, migrations, pipelines |
| `devsecops-containers` | CI/CD, containers, provenance, policy, promotion |
| `ai-ml-mcp` | models, inference, retrieval, evaluation, MCP |
| `docs-testing` | tests, fixtures, docs, examples, public surfaces |
| `research-current-docs` | version-, Region-, or release-sensitive facts |
| `tdd` | strict tester-owned RED and coder-owned minimum GREEN for code |

## Dependency version policy

Plans and implementations do not use model memory as proof of a dependency
version or API. Existing user, plan, manifest, lockfile, and runtime pins remain
the target unless an upgrade is explicitly requested. The workflow fetches
official documentation for that exact target.

For a new dependency without a specified version, the workflow checks official
release and support sources, selects the newest project-compatible stable
release or appropriate officially designated LTS line, and excludes previews by
default. It records the selected version, source, retrieval date, and
compatibility rationale. Required work stops if that evidence is unresolved.

## Verification contract

Every implementation report contains:

```text
Changes:
Checks run:
Result:
Remaining concerns:
```

“Verified” means a command, code inspection, or primary source supports the
claim. “Inferred” means evidence is indirect. “Not tested” means no check ran.
An omitted or unexecuted test is never reported as passing.

## Validate the toolkit

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
python3 evals/score.py measured-result.json
```

The first two commands return exit code `0` on success. The scorer returns `0`
for a complete valid ten-scenario result and `2` for invalid input. It does not
run a model or fabricate benchmark results.

## Limits and recovery

The toolkit does not publish, deploy, migrate live data, change cloud resources,
or modify external settings without explicit authority. When the same approach
fails twice, the coordinator stops retrying it and replans or reports the
blocker. To roll back this toolkit, restore the repository’s prior OpenCode
assets; the original `code-agents` checkout remains a separate baseline.

See `CURRENT_ARCHITECTURE.md`, `LOCAL_AGENT_ARCHITECTURE.md`,
`MIGRATION_PLAN.md`, and `EVALUATION.md` for design evidence and tradeoffs.
