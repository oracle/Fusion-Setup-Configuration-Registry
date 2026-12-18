# Supplied parent number during Learning Path creation

## Intake and mapping

Preserve `learningItemNumber` whenever supplied by the user or workbook. A
populated number is the requested creation identity; verify it is unused.
For blank or omitted numbers, omit the root number and section parent-number
references so Fusion generates the identity. Never generate a business number
locally. Ignore supplied numbers only on an explicit user instruction.

`learning_path_creation.rows` retains the explicit root number and copies it
into every new activitySections row's `learningItemNumber`. A section reference
supplied independently must exactly match the root number. A child number in
an otherwise generated-number request is rejected. Keep `PathImportKey` and
`PathSectionImportKey` unchanged. Continue omitting generated parent IDs, section
IDs/numbers and activity-association IDs/numbers. Activities still refer to their
new section through `PathSectionImportKey`, and to the existing catalog item
through `elearnId`; do not copy the path number into an activity identity.

## Current registration qualification

Do not change Learning Paths to the Self-Paced BO's surrogate-key design.
Before an explicit-number structured load, require the current Core-resolved
schema and template to establish all of the following:

| Component field | AttributeType | AttributeMapKeyReferenceType | UserKeyAttrNames |
| --- | --- | --- | --- |
| learningPaths.learningItemId | ORA_SURROGATE_KEY | LOCAL | learningItemNumber |
| activitySections.learningItemId | ORA_PARENT_SURROGATE_KEY | PARENT | learningItemNumber |
| activitySections.learningItemNumber | ORA_FOREIGN_KEY | FOREIGN_USER_KEY_EXCLUDE | Not used by this gate |

The inherited section number is a transport reference, not a section REST
business field or another import user key. Validate its current registered
column, scalar type/length and payload-exclusion mapping separately from
Describe business-field writability and code LOVs. Missing or contradictory
metadata blocks the load; do not relax checks, publish a BO or switch routes.
The root number remains a normal supplied parent field.

APEX authoring inspection confirmed that the parent has number-based identity
resolution and the section derives its parent learningItemId from
learningItemNumber. This establishes configured resolution support, not automatic
copying between source rows or current publication to every target. The runtime
must still qualify the current published schema. No endpoint or Core change is
part of this implementation.

## Approval, readback and recovery

Keep exact-number collision checking, title-duplicate checks, identity/access,
activity eligibility, graph, payload and Core's single approval gates. An existing
supplied number is a reconciliation case, not permission to merge into it.

Retain the inherited reference in the canonical rows and validate it against
Core's actual capture. Reject omitted, changed, mismatched or extra captured
fields. For mixed bulk input, preserve each path's supplied/generated mode and
its own import keys; a blank aggregate cell does not become a supplied number.

Read back the exact supplied root number and complete section/activity graph.
Section responses can omit their parent number: validate each returned section
self link under the verified parent's collection and compare the parent number
when the response includes it. Skip only that transport field during section
business-field comparison. Never skip the root-number comparison.

A failed or partial load may already have created the parent. Reconcile the
original receipt and current graph; never replay creation to fill missing
children automatically. Local regression tests cover both numbering modes,
metadata failures, mixed bulk capture, tampering and readback. A separately
approved live test is still needed to establish explicit-number runtime acceptance.
