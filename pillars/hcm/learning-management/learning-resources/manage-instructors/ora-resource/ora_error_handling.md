# Manage Instructors Error Handling

VILT lookup errors are not empty choices. Block on incomplete paging, changed or
cross-target/provider choices, disabled providers, inactive accounts, duplicate
associations, missing deployed child BO/key mappings or missing provider-specific
contracts. Preserve the request and any successful instructor root creation.
Never recreate that parent or replay uncertain upload/initiation. Core monitors
accepted child requests; separately verify exact association readback. Association
success does not imply external-user validation or scheduling readiness. See
[Instructor VILT](../references/instructor-vilt.md).

For `operation=update`, first follow the [Instructor maintenance extension](../../references/instructor-maintenance.md). The creation rules below apply only to creation. Updates bind one existing instructor and retained person, preserve Set/DFF values, validate only requested supported changes and never apply the creation duplicate exclusion.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Person is missing, invalid, inaccessible, or ambiguous | Block the row and request a supported precise identifier or selection |
| Existing instructor is found | Show its identifier/status and exclude the row from creation |
| Supplier or other excluded child data is supplied | Stop; request explicit removal or deferral |
| Assignment is not ACTIVE | Block pending verified contract; no warning-acceptance override |
| Friendly spreadsheet is unreadable or has invalid columns | Return a business-field correction or regenerate the friendly workbook; do not substitute the raw Data Loader template |
| Exact immutable-load approval is absent or stale | Stop before upload; obtain the shared Task Hook approval for the current proposal and final artifact only |
| Create fails or outcome is uncertain | Stop without automatic retry; read back and reconcile before another attempt |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Person identifier is absent or unreadable | Correct the affected row |
| duplicate | The person already has an instructor resource | Use the existing instructor or change the person |
| selection_required | Person or supplier is ambiguous | Select one documented option |
| approval_blocker | Shared final-artifact approval is absent/stale | Review and approve the current immutable load |
| execution_failure | Create or child-data operation fails | Read back, report sanitized details, and request one safe next action |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Proposal | Verified person, number, department/location when available, assignment status, supplier, Set/flexfields, warnings, validation, and action |
| Post-create | Created, existing, blocked, and failed rows plus instructor identifier, status, availability, and child-data results |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Person was not supplied | Do not derive or recommend one |
| Existing instructor is found | Do not create a duplicate |
| Proposal changed after approval | Do not reuse the earlier approval |
| Mutation outcome is uncertain | Do not automatically retry |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IN.APPROVAL_GATE | decision | 5 | execution_gate | approved->IN.READY;missing->IN.BLOCKED;changed->IN.BLOCKED;failure->IN.FAILED | IN.ENFORCE_DESIGN | stop | Confirm the exact proposal and route before preview; only the later live Core load approval or exact native batch approval authorizes dispatch |
| IN.READY | terminal | 6 | terminal | none | IN.APPROVAL_GATE | continue | Every selected row and final artifact pass; eligible for shared preview, not upload authorization |
| IN.BLOCKED | terminal | 7 | terminal | none | none | continue | Input, dependency, lookup, design, or approval blocks the requested create or update |
| IN.FAILED | terminal | 8 | terminal | none | none | continue | Validation or readiness evaluation fails unexpectedly |

## Optional meeting-template child

Stop on unsupported provider response mapping, changed template choices, loader mismatch or ambiguous parent/readback. Preserve provider-validation success and any previous root/account success separately. Never retry provider validation or an uncertain template load automatically. See [Instructor VILT](../references/instructor-vilt.md#optional-meeting-template-association).

For the chat journey use [journey reconciliation](../references/instructor-vilt-journey.md).
Keep `empty`, `mapping_failed` and `persistence_failed` template outcomes distinct;
each leaves requested template setup pending without discarding provider acceptance.
Reconcile an in-flight operation before any new submission. An expired approval
requires a fresh live preview; persisted stage state cannot restore approval.
