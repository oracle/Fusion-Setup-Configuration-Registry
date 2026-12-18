# Product Families Export Dependency

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MPF.BASELINE | step | 20 | resolve_dependency | satisfied->MPF.DUPLICATES;unavailable->MPF.ISSUES | MPF.INPUT | stop | Input duplicates are excluded and existing rows must be compared |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Input | Map the two text fields and compare all proposed rows for duplicate codes/names |
| 2 | Current task export | Obtain or bind the fresh populated export selected by the owning workflow |
| 3 | Existing-row comparison | Read all family pairs and evaluate code/name conflicts before import handoff |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| MPF.EXPORT | Current Product Families data export | Yes | Every import preparation | Verify | shared.setup-export.task-level-export, data mode, exact target and PJT_MANAGE_PRODUCT_FAMILIES | inspect_product_family_export | Existing-family duplicates must be checked before importing; header-only templates contain no current rows | The workflow obtains the native export; no reference-list selection is requested | Complete existing code/name pairs and completed export receipt |

## Export Handling

The skill's workflow explicitly selects a populated setup-data export for this
comparison. The owning export workflow supplies the package, task/target binding,
completion and native schema. Keep it in the active project's exports directory.
A fresh same-task completed empty data export is valid evidence of no existing
families; a blank worksheet or header-only template is not that evidence.
A real acquisition failure remains an export failure, not a duplicate finding.
