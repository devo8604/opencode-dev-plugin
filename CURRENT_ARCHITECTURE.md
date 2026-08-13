# Current Architecture Audit

## Scope and baseline

This audit covers the cloned `code-agents` tree: `AGENTS.md`, `.agents/`,
`.codex/`, the full `plugins/engineering-team/` plugin, its metadata, skills,
agent templates, references, scripts, prompt budgets, tests, evaluations, and
documentation. The source worktree had existing uncommitted changes, so it was
inspected without modification.

The source contains 13 workflow skills, 14 specialist agent templates, 57 skill
files, 9 validator or installer scripts, 19 test files, and 5 evaluation files.
Its prompt budget records about 7,057 words in skill entrypoints, 4,806 words in
agent instructions, and 7,905 words in on-demand references. The largest
modeled composite prompt is 3,066 words before project code and conversation.

## Inventory

| Area | Current components | Assessment |
| --- | --- | --- |
| Agents | architect, API, client, UX, UI, AI/ML, data, GovCloud, DevSecOps, security, docs research, writer, test, quality | Strong expertise, but too many routing choices and overlapping policies |
| Skills | install, bootstrap, plan, deliver, diagnose, DevSecOps, audit, remediate, iterative security, orchestrate, review, current docs | Clear workflows, but composition creates long control paths |
| Orchestration | routing matrix, work packages, ownership, nested skills, specialist delegation, append-only ledgers | Rigorous for frontier models; high bookkeeping and recovery cost locally |
| Context | skill catalog, progressive references, prompt budgets, project `AGENTS.md`, evidence ledger | Progressive disclosure is valuable; aggregate instructions remain large |
| Validation | prompt, template, workflow-link, ledger, docs, release, and evidence validators | Deterministic checks are a strength; many validate framework bookkeeping |
| Evaluation | fixture scorer, live Codex capture, provenance schema, nine workflow scenarios | Careful evidence handling; coupled to Codex topology and stage vocabulary |
| Documentation | large README, developer guide, public-surface inventory, checklists | Thorough, but the workflow cannot be learned from a few files |

## Strengths to retain

- Inspect repository evidence before planning or editing.
- Load detailed references only when the affected boundary requires them.
- Keep public contracts compatible unless a break is explicitly approved.
- Verify volatile external claims against target-matched primary sources.
- Make the smallest coherent change and report commands and results honestly.
- Treat security, GovCloud, data migration, and external mutation as risk gates.
- Use deterministic validation and measurable evaluations.
- Preserve unrelated work and distinguish verified, inferred, and untested work.

## Local-model failure modes

1. **Routing consumes reasoning.** Fourteen roles and thirteen skills make task
   selection a hard problem before software work starts.
2. **Policy is duplicated.** Compatibility, documentation, evidence, TDD,
   dependency, path, and authority rules recur in most agent prompts.
3. **Delegation is the architecture.** Plans routinely route work through
   architects, implementation owners, test owners, reviewers, and security
   reviewers. A local model must maintain identities and handoffs instead of
   code state.
4. **State is over-structured.** Work-package graphs and digest-chained ledgers
   are useful for large autonomous runs but costly for ordinary changes.
5. **Every change resembles a program.** Even narrow edits inherit red/green/
   recheck/integrate lifecycle and documentation inventory requirements.
6. **Failure recovery is indirect.** Composite workflows can resume and
   delegate, but a smaller model benefits from inspecting one failure and
   making one corrected attempt.
7. **Fresh review is expensive.** Reviewers may receive routing, ledgers,
   evidence policy, and prior orchestration instead of only criteria and diff.
8. **Evaluation rewards framework conformance.** Existing fixtures emphasize
   package counts, topology, dependency labels, and exact stage names more than
   correct repository outcomes per token and tool call.
9. **The default tool and knowledge surface is broad.** Permanent specialist
   roles and MCP assumptions expose choices that most tasks do not need.
10. **Long-horizon orchestration assumes frontier reliability.** Correctness
    depends on consistent ownership, IDs, budgets, transitions, and nested stop
    rules across many turns.

## Classification

| Component | Decision | Replacement or reason |
| --- | --- | --- |
| Repository-first inspection | KEEP | Core workflow starts with tree, guidance, config, then relevant files |
| Progressive disclosure | KEEP | Small skills link optional checklists |
| Prompt budgets | SIMPLIFY | One validator caps role, skill, and default-context words |
| Current documentation evidence | SIMPLIFY | Short research checklist and optional evidence note; no mandatory global ledger |
| 14 autonomous specialists | MERGE | Coordinator, bounded worker, and fresh-context reviewer; expertise becomes overlays |
| Plan/deliver/orchestrate | MERGE | One core workflow with small, medium, and large paths |
| Diagnose workflow | SIMPLIFY | Dedicated debug skill with hypothesis and retry limits |
| Security audit/remediate/iterate | MERGE | Risk-triggered security overlay plus optional deeper review |
| DevSecOps workflow | SIMPLIFY | On-demand checklist; external mutation remains separately authorized |
| Bootstrap and global installer | REMOVE | OpenCode discovers checked-in `.opencode/` configuration directly |
| Test-only autonomous owner | REMOVE | One coding agent owns a coherent small change and its tests |
| Work-package DAG | REMOVE | Ordered bounded steps in a compact state file |
| Digest-chained orchestration ledger | MAKE OPTIONAL | Plain YAML state is sufficient; Git and test output provide durable evidence |
| Large role-routing matrix | REMOVE | Risk triggers select overlays, not workers |
| Public-doc inventory validator | SIMPLIFY | Review checklist verifies affected docs and examples only |
| Codex live capture harness | MERGE | Model-agnostic JSONL results and an OpenCode/Ollama command adapter |
| Fixture topology scorer | REMOVE | Outcome, tokens, tools, reads, delegation, tests, and hallucination metrics |

Every removed orchestration capability is replaced by bounded steps, explicit
compact state, targeted verification, Git history/diff, and an optional fresh
review context. This lowers framework overhead without removing engineering
discipline.
