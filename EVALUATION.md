# Evaluation

## Baseline evidence

The inspected source working tree passed 197 unit tests. Its nine evaluation
fixtures also passed, but live execution was pending. Those fixtures validate
package graphs, lifecycle labels, and dependency decisions in hypothetical
read-only prompts; they do not edit or test application code. Therefore they
are framework validation, not a coding-quality baseline.

Static source proxy:

| Metric | Original | Simplified target |
| --- | ---: | ---: |
| Autonomous role files | 14 | 3 |
| Workflow/specialist skill entrypoints | 12 | 11 small skills |
| Skill body words | about 7,169 | at most 2,600 |
| Agent instruction words | about 4,840 | at most 850 |
| On-demand reference words | about 7,905 | 0 separate reference pack |
| Default delegation | common in complex work | denied |
| Normal delegation depth | up to 1, with composed workflows | 0; maximum 1 when explicitly useful |

These are static context proxies, not measured model tokens. Runtime comparison
must use the same OpenCode version, exact model artifact and quantization,
runtime settings, context limit, permissions, and fixture repositories.

## Scenario suite

`evals/scenarios.json` defines the requested ten categories: bug fix, small
feature, medium feature, failing-test diagnosis, refactor, security change,
GovCloud, documentation, API, and AI/ML. A complete measured result records for
each scenario:

- completion, correctness, and external test success;
- tool calls and file reads;
- unnecessary reads outside the scenario's relevant-file set;
- prompt and generated tokens;
- agent invocations;
- hallucinated action claims; and
- elapsed inference work.

## Fair comparison protocol

1. Create one deterministic fixture repository and hidden oracle per scenario.
2. Adapt the original instructions to OpenCode without simplifying their
   semantics, so the harness is not confounded with the architecture.
3. Use a pristine copy, cold session, identical model/runtime settings, and the
   same timeout for each run.
4. Capture raw events, token counts, wall time, Git status/diff, and final text.
5. Run hidden oracle tests outside model-visible context.
6. Detect final claims not backed by events, diffs, or test output.
7. Repeat at least three times for development and five for a release decision.
8. Report each scenario plus category and overall aggregates; do not hide
   failures behind one median.

Primary gates are oracle correctness, acceptance criteria, no forbidden
contract changes, truthful verification claims, and candidate completion no
worse than baseline. Efficiency is judged only after correctness.

## Current result

Verified now: source tests pass; simplified structure and workflow validation
are available and run locally. Not tested: a live Ollama/MLX model comparison.
No exact model artifact or running inference endpoint was supplied, so this
repository does not invent performance numbers. Use `evals/score.py` to validate
and compare captured results when those runs are available.
