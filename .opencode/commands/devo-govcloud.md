---
description: Implement or review AWS GovCloud work with partition checks.
agent: coordinator
subtask: false
---
Load the aws-govcloud skill and the core-workflow skill. Identify partition and
Region, verify volatile claims from current AWS sources, then proceed in bounded
steps. Do not mutate AWS resources without separate explicit authority.

Request: $ARGUMENTS
