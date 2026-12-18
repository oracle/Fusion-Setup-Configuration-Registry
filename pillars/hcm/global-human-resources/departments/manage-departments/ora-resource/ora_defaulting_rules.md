# Manage Departments Defaulting Rules

## Purpose

Defines source-backed defaults, preservation behavior, and no-default rules for
Manage Departments. This file does not own input validation, lookup mechanics,
design policy, payload construction, or execution routing.

## Defaulting Precedence

| Priority | Condition | Required Action | Outcome |
|---|---|---|---|
| 1 | A valid explicit value is supplied and user override is allowed | Preserve the supplied value | preserved |
| 2 | An edit omits a field that must retain its current value | Preserve the freshly read current value | preserved |
| 3 | Exactly one Standard Defaults row applies | Apply that default | applied |
| 4 | No defaulting or preservation rule applies | Make no change | not_required |
| 5 | A required resolver is unresolved, ambiguous, or failed | Apply no value and stop | blocked |
| 6 | Multiple conflicting default rows apply to the same field | Apply no value and stop | blocked |
| 7 | A supplied value conflicts with a non-overridable default | Apply no value and stop | blocked |

## Metadata Default Gate

Before applying any Standard Defaults row, confirm that current operation-specific Data Loader metadata exposes the field and confirms the value as an accepted default or required constant. If an optional default is not confirmed, omit the field; if current metadata marks the field required and no valid value resolves, ask only for that required value and block authoring. A fixed technical discriminator may be retained only when this task contract requires it to identify the exact business-object section; never promote an example value to a default.

`ClassificationName` is mandatory in every emitted `Organization`, `OrgUnitClassification`, and `OrgInformation` row for every mutation. Use the exact task value below; never omit it as optional, unchanged, or non-key. If the live template lacks the attribute, block as a catalog mismatch.

For Department creation, never leave both `SetId` and `SetCode` empty in the classification row. When neither is supplied, resolve the task default `COMMON` through `resolve_department_set` and populate the live-template-supported set field. Optional attribute metadata does not waive this requirement; block before preview if the set cannot be resolved or represented.

## Standard Defaults

| Field | Default Value | Applies When | Can User Override? | Resolver | If Unavailable or Invalid |
|---|---|---|---|---|---|
| ClassificationName | Department | Every emitted Organization, OrgUnitClassification, or OrgInformation row | No |  | Block on missing or inconsistent value or unsupported metadata |
| EFF_CATEGORY_CODE | DEPARTMENT | An OrgInformation row is built | No |  | Block when the loader contract does not support the Department EFF category |
| Status | A | An included OrgUnitClassification row omits Status | Yes |  | Block when an explicit value is invalid |
| SetCode | COMMON | A create classification row omits both SetId and SetCode | Yes | resolve_department_set | Block before preview when the supplied or default set is unresolved or unsupported; never omit both set fields |

## Preservation and No-Default Rules

| Field or Situation | Applies When | Required Behavior | Outcome |
|---|---|---|---|
| Omitted edit value | An edit omits an existing value and no Standard Defaults row applies | Preserve the fresh current value | preserved |
| OrgInformation SequenceNumber | An EFF row is built using a key that includes SequenceNumber | Preserve the freshly read sequence for an existing row; for a new row, confirm the chosen sequence is unused in the resolved organization/context. Never apply an unconditional default of 1 | preserved or validated |
| Date-effective split deletion range | delete-effective-split is requested | Never default the retained EffectiveStartDate or deletion EffectiveEndDate; use only freshly resolved boundaries and omit non-key attributes | not_required |
| Related organization value | The value is omitted | Never infer it; require one exact resolved reference when validation says it is mandatory | not_required |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEPT.DEFAULTS | decision | 5 | apply_default | applied->DEPT.DESIGN;preserved->DEPT.DESIGN;not_required->DEPT.DESIGN;blocked->DEPT.ERROR | DEPT.DEPENDENCIES | stop | After validation, current-state reads, and required resolvers are complete |
