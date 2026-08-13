---
description: Show a practical overview of the local engineering plugin and how to use it.
agent: coordinator
subtask: false
---
Give the user a concise, practical guide to the Devo local engineering plugin.
Do not inspect the repository or call tools unless the user asks for project-
specific advice.

Cover:

1. The default loop: inspect, size, plan small, implement one unit, verify,
   review, and finish or continue.
2. Task sizes: small uses inspect/implement/verify; medium uses a 2–4 step plan;
   large becomes independently verifiable small units.
3. Commands with one-line examples:
   - `/devo-bootstrap .` installs project-local assets from the globally loaded plugin.
   - `/devo-fix <bug>` makes a localized verified repair.
   - `/devo-implement <feature>` delivers the next bounded step, using TDD for code behavior.
   - `/devo-plan <project or feature>` creates durable `PLAN.md` plus native todos.
   - `/devo-debug <failure>` proves root cause before repair.
   - `/devo-review <scope>` performs a narrow read-only review.
   - `/devo-security <scope>` traces concrete security failure paths.
   - `/devo-status` validates `PLAN.md` and refreshes session todos.
   - `/devo-govcloud <request>` handles partition-aware AWS work.
   - `/devo-tdd <behavior>` uses enforced tester/coder RED-GREEN-RECHECK for code.
   - `/devo-plugin-help` shows this guide.
4. Agents: coordinator is the primary coder; reviewer is fresh-context and
   read-only; worker is optional and bounded; TDD tester owns executable tests
   and TDD coder owns minimum production changes. TDD handoffs go through the
   coordinator and ownership is enforced by the plugin.
5. On-demand skills: core workflow, debug, review, architecture, security,
   AWS/GovCloud, API/data, DevSecOps/containers, AI/ML/MCP, docs/testing, and
   current-documentation research.
6. New-project sequence: start OpenCode in the project, run `/devo-bootstrap .`,
   restart if skills do not refresh, run `/devo-plan <goal>`, then use `/devo-implement`
   to execute only the next pending todo per turn.
7. Native todos: medium and large work keeps one item in progress and marks it
   complete only after verification. Root `PLAN.md`, identified by its schema
   marker and Plan ID, preserves cross-session status and evidence. Small
   one-step work skips plan overhead.
   Native todos are session-local views only; `/devo-status` rebuilds them from
   stable plan item IDs and never trusts an older session list.
8. Evidence contract: report changes, commands actually run, results, untested
   areas, and remaining concerns. Never call an unrun test successful.
9. Dependency versions: preserve explicit/repository pins and fetch official
   docs for that target. For unversioned new dependencies, verify the newest
   compatible stable or appropriate official LTS line and record the source;
   never use model memory as version evidence.
10. Documents: `extract_document` converts supported office, spreadsheet,
    presentation, PDF, and text files into bounded text for summarization. Use
    it automatically for binary documents and report truncation.

End with three copyable prompts: a small bug fix, a complete project plan, and
implementation of only the next planned unit. Keep the entire response easy to
scan and under 700 words.
