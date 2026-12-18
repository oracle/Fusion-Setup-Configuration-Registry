# Live dependency readiness

Only inspection and implementation reach these dependencies. The exact technical
checks are in the [execution contract](../references/execution-contract.md).

## Dependencies

| Order | Dependency | Boundary |
|---:|---|---|
| 1 | Initialized project and active authenticated target | Reuse known context; stop on mismatch. No user-supplied host or inferred quarterly release. |
| 2 | Optional bounded REST diagnostics | Skip by default. Only an explicit diagnostic request selects the GET; retain a sanitized receipt and treat failure as advisory for FSM. Returned notification data is not runtime evidence. |
| 3 | Effective task catalog and export privileges | Confirm available task and supported CSV export/import flags before dispatch. |
| 4 | Validated native template and fresh current export | Reuse a valid same-environment native template; age alone is advisory. Export a template only when required metadata is missing or invalid. Obtain fresh current business-state evidence through shared.setup-export.task-level-export and shared.validation.setup-data-validator; preserve required job approval and never retry a POST automatically. |
| 5 | Validated evidence | Match task, environment, required members, exact schema, encoding/BOM/quoting/line endings, timestamp, and hash. Trusted quarterly release is optional and must not conflict. |
| 6 | Review artifacts | Account for every eligible row in scope decisions; create complete chat inventory and selection CSV with immutable provenance. |
| 7 | Selection and import dependencies | Implementation only: confirmed unique targets, explicit states, raw-row package, then core.data-loader/Task Hook validation and its submission approval. |
| 8 | Continuation | Existing execution reference and approved archive are required for status/readback; do not re-enter submission. |

Show export consent as environment, purpose, exact request values, and effect in
chat. Keep export-intent.json internal; it is not a business deliverable.
Permission for export jobs does not authorize notification changes. Follow
repository approval requirements without adding another import approval gate.

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.CHECK_DEPENDENCIES | step | 4 | resolve_dependency | ready->TPN.REVIEW_INVENTORY;blocked->TPN.RETURN_VALIDATION_FAILED | TPN.VALIDATE_INPUT | stop | Validate task support and required export consent, reuse a valid native template or obtain one when needed, obtain required fresh current evidence through shared services, and validate it; optional diagnostics never gate FSM and inspection never reaches import |
