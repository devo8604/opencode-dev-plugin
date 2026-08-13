---
name: ai-ml-mcp
description: Use for model integration, inference, retrieval, evaluation, AI data contracts, or MCP servers and clients.
---

# AI/ML and MCP overlay

Define objective, baseline, quality metrics, latency, memory, cost, data
boundary, and reproducibility before implementation. Pin model, framework,
runtime, prompt, and evaluation inputs when results depend on them. Test
representative, adversarial, privacy, injection, malformed, timeout, and
resource-limit cases. Separate deterministic product tests from variable model
quality evaluations.

For MCP, preserve tool/resource names, schemas, capabilities, transport,
authorization, cancellation, concurrency, errors, and sensitive-data behavior.
Verify current protocol or SDK details when version-sensitive. Do not send
project data to an external model or mutate a production service without
explicit authority. Report variance and untested model behavior honestly.
