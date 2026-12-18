# Grants Reference Type Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| GRT.TASK_BASELINE | Bound native task and completed populated acquisition | Yes | Inspection or configuration reconciliation | Verify | Owning task export workflow | verify_grants_reference_native_package | A known setup baseline is required for comparison and verified absence | Restore the exact task and populated export in the selected project if the baseline is missing or incomplete | Acquisition context and complete saved setup rows |
| GRT.SAVED_IDENTITY | Resolved full Name | Yes | Name-based inspection or configuration | Verify | Verified populated acquisition | find_grants_reference_type_by_exact_name | Current values and language rows must belong to the intended Name | Resolve ambiguous Name variants before materializing a change | Exact saved parent and language rows or verified absence |
| GRT.FSM_READINESS | Grants Management offering readiness, setup privileges and native route | Yes | Before a setup mutation is handed to the owning workflow | Verify | Invoking workflow readiness and owner validation | | Import requires an available task, CSV support and target setup privileges | Ask the implementation owner to restore the required target readiness or access | Task and owner workflow readiness |
| GRT.CREATE_LANGUAGE | Target language catalog and source code | Conditional | Create needs a native code or verification of generated rows | Lookup in preparation | Selected Fusion target | resolve_create_languages | Identifies installed languages and source code when needed | Hold dependent preparation or verification on incomplete evidence | Catalog and qualified package strategy |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GRT.DEPENDENCIES | decision | 30 | resolve_dependency | ready->GRT.DESIGN;blocked->GRT.ISSUES | GRT.BASELINE | stop | Consume completed owner and local lookup outcomes. Confirm readiness, baseline context and identity. Validate retained catalog evidence only on the applicable Create branch |
