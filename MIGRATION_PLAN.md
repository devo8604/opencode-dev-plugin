# Migration Plan

## Change contract

Outcome: an OpenCode-first engineering toolkit that works with 20B–30B local
models using one active coding agent, small prompts, bounded steps, optional
overlays, and measured verification.

Compatibility: this is a replacement distribution, not an in-place compatible
upgrade of the Codex plugin. Source skill names, agent names, installer commands,
and orchestration ledgers are intentionally not public contracts in the new
stack. The original checkout remains untouched for rollback and comparison.

## Component map

| Existing component | Action | New component |
| --- | --- | --- |
| `AGENTS.md` repository policy | simplify | short root guidance and coordinator invariants |
| plugin manifest and marketplace | remove | checked-in OpenCode project config and docs |
| 14 custom agent TOMLs | merge | coordinator, worker, reviewer Markdown agents |
| bootstrap project context | remove | incremental discovery in `core-workflow` |
| plan, deliver, orchestrate | merge | task-size branches in `core-workflow` |
| diagnose failure | simplify | `debug` skill |
| review system change | simplify | reviewer agent plus `review` skill |
| audit/remediate/secure loop | merge | security overlay with risk-based escalation |
| DevSecOps workflow | simplify | containers/DevSecOps overlay |
| documentation verifier | simplify | `research-current-docs` skill |
| architecture agent | merge | architecture overlay |
| API, client, data agents | merge | APIs/data overlay |
| GovCloud agent | merge | AWS/GovCloud overlay |
| AI/ML agent | merge | AI/ML/MCP overlay |
| writer and test agents | merge | documentation/testing overlay |
| detailed boundary references | optional | small overlay checklists loaded only on trigger |
| work packages and routing matrix | remove | 2–4 bounded steps and one writer |
| orchestration/security ledgers | optional | concise YAML working state |
| prompt budget validator | remove | structural validation remains; prompts are governed by workflow clarity rather than fixed word ceilings |
| workflow reference validators | simplify | structure/link validator |
| release/install validators | remove | no global installation mutation |
| Codex-specific live evaluator | merge | harness-neutral scenario/result schema and scorer |
| topology fixtures | remove | ten repository-outcome scenarios and efficiency metrics |
| README and developer guide | merge | one quick workflow guide plus architecture docs |

## Ordered implementation units

1. Add OpenCode role and command entrypoints with minimal permissions.
2. Add core workflow skills and compact state template.
3. Add specialist overlays and risk triggers.
4. Add prompt/structure validators and tests.
5. Add ten evaluation scenarios and comparison scorer.
6. Rewrite usage documentation and run all checks.

Each unit is verified before the next. No dependency or external service is
required; scripts use the Python standard library. Rollback is removal of the
new target directory or continued use of the untouched original checkout.
