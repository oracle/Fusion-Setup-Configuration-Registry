# Standalone sales pool exclusion rules — dependency readiness

## Dependency Rules

| Dependency | Required When | Readiness Check | If Missing |
| --- | --- | --- | --- |
| Fresh matching template and current export | Inspecting a requested change | Check manifest, provenance, member names and ordered headers. | Obtain both artifacts through the task export workflow. |
| Populated rule and its associated rows | Evaluating an update or retirement | Identify the context, query group, query and sibling rows in the baseline. Zero query rows provide no update fixture. | Hold the update. |
| Attribute and value contract | Adding or changing a criterion | Establish the task-specific accepted attribute, operator, value type, and reference resolution. | Record the unresolved contract. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SSPE.READY | decision | 30 | resolve_dependency | ready->SSPE.DESIGN;missing->RETURN_ISSUES | SSPE.CONTEXT | stop | Verify prerequisites for the requested operation |

## Workbook guidance

Task entry traces to `VRM_MANAGE_REVENUE_SET_UP_ADMINISTRATION_PRIV`. Check actual caller authorization for the route, row scope, field projection, filtering, sorting and related counts. Derive identity and context from the trusted session. Never grant a capability from a model flag, seed role name or caller-supplied anonymous flag.

Use **Taskflow Modes and Guards**, **Mode Interpretation Policy**, and **ESS Relationships** to separate setup entry, persistence and scheduled consumers. The workbook qualifies zero selected ESS consumer paths for this task. A read request does not submit or retry a job.
