# Statement cycle design checks

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity | Resolve the header independently from dates and intervals |
| 2 | Dates | Identify each business unit's intended issues and exceptions |
| 3 | Effect | Compare requested changes with the original design and disclose downstream use |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Existing-cycle change | Error | | A change to one business unit could alter an unrequested unit's date or skip choice | Separate each unit's changes and reconcile all affected dates | Yes, revised design |
| Calendar review | Error | | Duplicate or conflicting proposed dates for the same parent and business unit | Resolve the exact date row before preparation | Yes, corrected request |
| Interval change or omission | Error | | Effect on existing date rows is unknown | Obtain the intended date schedule and import behavior | No automatic deletion |
| Import, retirement, rename or rollback | Error | | Operation or field effect lacks qualification | Return the operation-specific evidence gap | No automatic submission |
| One-description import or reverse update | Error | Unfiltered full task export, empty compatible template, validated archive | The export request included a filter or its criteria cannot be verified. The source, design or ZIP changed. The native validation or its boundedDescriptionCheck failed. The original or new description is blank. The target has a date row. | Stop before preview or upload. Return unmet conditions and retain the offline design. | Obtain fresh evidence and repeat confirmation for the revised design |

For a controlled import, bind the export process and request showing zero criteria to the actual baseline hash. Inspect the native validation report and compare the archive to the confirmed design. Require exactly one header and zero date or interval data rows, retaining all CSV member headers. Preserve every other header field including descriptive flexfields. For forward verification compare all business fields, keys and record counts in all three members, excluding only declared audit fields. Stop on any unintended change. For reversal require the verified fresh forward export, the exact original nonblank value and the stored forward value on the existing header. Apply the same source and archive checks before its separate approval, then verify full restoration using a new export.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| STCY.REVIEW_CHANGE | decision | 30 | design_enforcement | complete->STCY.RETURN_PLAN;blocked->STCY.HANDLE_ERROR | STCY.CHECK_DEPENDENCIES | stop | Review the intended change, preserving all other business units and calendar rows |
