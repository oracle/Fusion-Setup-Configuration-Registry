# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task-level export | Export Checklist Templates data when an existing-source comparison is required |
| 2 | Setup-data validation | Validate the source against the selected Checklist Templates task contract |
| 3 | Reference-data validation | Validate reference data when the current source contract requires it |
| 4 | HCM Data Loader | Prepare the immutable archive, preview it, obtain approval, and submit through core.data-loader |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CHKT.SCHEMA_VALIDATION | Current Checklist schema validation | Yes | Every source preparation or import | Verify | core.data-loader validation result | | The task manifest requires HCM Data Loader routing and current source validation | Correct validation findings before preview | Validated source artifact |
| CHKT.APPROVED_ARCHIVE | Approved immutable archive | Yes | Upload or initiation is requested | Verify | core.data-loader preview and approval lifecycle | | The task route requires an approval bound to the final archive | Approve the exact validated archive before submission | Approved archive and approval evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | The required validation or approval evidence is current and matches the source | No |
| Blocked | The source is unvalidated, changed after validation, or lacks current approval | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CHKT.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | ready->CHKT.ENFORCE_ROUTE;blocked->CHKT.HANDLE_ISSUE | CHKT.VALIDATE_INPUT | stop | After source validation |
