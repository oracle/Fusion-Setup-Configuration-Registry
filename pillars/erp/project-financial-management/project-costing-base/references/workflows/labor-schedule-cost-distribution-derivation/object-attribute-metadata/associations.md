# Labor Schedule Cost Distribution Derivation object relationships

Use these parent/child bindings when interpreting repeated objects. A root is not automatically the rule stage collection; use the workflow stage and product evaluation relationship below.

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| Labor Cost Distribution | LaborScheduleCostDistribution | Root | N | RunTargetId |
| Person Assignment | PersonAssignment | Root | N | RunId |

## Product evaluation relationships

| Stage | Object | Identity key | Child object |
| --- | --- | --- | --- |
| Rules | Labor Cost Distribution | RunTargetId | Person Assignment |
| Rules | Person Assignment | RunId,AssignmentId,EffectiveStartDate,EffectiveEndDate | — |

Do not join objects by similar display labels. Preserve the supplied parent relationship, effective dates and transaction/run identifiers. Objects absent from the workbook fact list are not selectable conditions merely because they are registered.

## Join between the objects

Join Person Assignment to Labor Cost Distribution using the run identifier:

```text
PersonAssignment.RunId = LaborScheduleCostDistribution.RunId
```

At the underlying column level, this is `Person Assignment.RUN_ID = Labor Cost Distribution.RUN_ID`. Preserve the object identity keys and evaluation relationships listed above; the join key does not replace those identity keys.
