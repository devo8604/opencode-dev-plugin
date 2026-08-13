---
name: architecture
description: Use for cross-boundary design, major refactors, shared contracts, migrations, or large-task decomposition.
---

# Architecture overlay

Map current components, contracts, ownership, state flow, failure paths, and
deployment order from code. State verified facts, assumptions, and unknowns.
Prefer the smallest reversible design and existing patterns. Define observable
behavior and compatibility before files. Split delivery into independently
verifiable vertical units; do not create a large agent plan. Include rollback
or forward recovery for stateful changes. Stop when the next unit has clear
inputs, output, files, risks, and verification.
