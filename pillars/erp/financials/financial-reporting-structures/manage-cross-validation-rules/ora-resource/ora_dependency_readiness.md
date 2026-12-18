# Cross-Validation Rules Handoff Dependencies

## Responsibility Boundary

This is a reference-only file with no Task Nodes and no task validation/dependency resolvers. The developer's 2026-11-24 policy delegates data validity to FBDI. Do not block on missing task-owned code/value/hierarchy verification, audit confirmation or current-rule comparison. Do not request an FSCR support implementation for removed checks.

The selected implementation workflow still establishes its project, target environment, active Run Book and task context. Core Data Loader still requires a supported native source, registered FBDI route, immutable preview and approval. These are existing workflow prerequisites, not new task-owned data validators. Report their actual missing inputs through their owning skills without changing core behavior.

Oracle documents auditing as a prerequisite for cross-validation-rule maintenance. This skill neither verifies nor enables audit policy under the developer's chosen validation policy; it does not claim audit readiness. Report any resulting Oracle rejection through Data Loader's status/error workflow rather than attempting another route or automatic retry.

## Sources

Developer's FBDI-only scope and latest validation-policy instruction. [Oracle 26D import processing](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-cross-validation-rules-import-data-is-processed.html). The [file-based handoff](../references/local-file-workflow.md#file-based-data-loader-handoff) uses the release Data Loader and Run Book contracts.
