# Account Hierarchy Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Chart of accounts value set | Resolve one exact value set through the documented read-only Value Sets API. |
| 2 | Hierarchy values | Resolve every distinct hierarchy Value through the documented read-only child Values API. |
| 3 | Handoff route | Confirm the declared core.data-loader route for imports. Package readability is checked at the later handoff gate; approval belongs to Data Loader after its preview. Preparation-only work needs neither a loader session nor approval. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| value_set_context | Existing chart-of-accounts value set | Yes | After reference lookups for hierarchy preparation or import | Satisfied | Evidence from HIER.RESOLVE_VALUE_SET | resolve_value_set_by_exact_code | The earlier lookup establishes the target value set; consume its evidence without repeating the request. | Correct missing or invalid evidence before package creation. | ValueSetId; ValueSetCode; MaximumLength; ValidationType; ValueDataType; ValueSubtype; ProtectedFlag |
| hierarchy_value_context | Existing hierarchy values | Yes | After reference lookups for hierarchy preparation or import | Satisfied | Evidence from HIER.RESOLVE_HIERARCHY_VALUES | resolve_hierarchy_value_by_exact_value | The earlier lookup establishes every hierarchy value and the flags used by later defaults. | Correct missing or invalid evidence before package creation. | ValueId; Value; SummaryFlag; EnabledFlag |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | The prior exact value-set and hierarchy-value lookup evidence is available and resolved-length validation passed. Approval and package readability are not prerequisites at this stage. | No |
| Blocked | Prior lookup evidence or resolved-length validation is missing or invalid. Stop without repeating completed lookups. | No |
| Unsupported | The request asks for FSM import, value creation in this task, or direct Fusion execution. Setup exports are delegated separately to shared.setup-export.task-level-export. | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HIER.CHECK_DEPENDENCIES | step | 5 | resolve_dependency | ready->HIER.APPLY_DEFAULTS;blocked->HIER.FAILED | HIER.VALIDATE_RESOLVED_INPUT | stop | Exact lookup evidence and resolved-length validation passed |
