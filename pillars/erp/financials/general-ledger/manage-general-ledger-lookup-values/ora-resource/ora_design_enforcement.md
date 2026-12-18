# Design Enforcement

<!-- fscr-supported-operations: update -->
<!-- fscr-evidence-unresolved-operations: create -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description -->

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GLLOOKUP.DESIGN | decision | 3 | design_enforcement | blocked->GLLOOKUP.STOP;reviewed->GLLOOKUP.REVIEWED | GLLOOKUP.DEPENDENCIES | stop | Validated input with known dependencies |

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Identity integrity | Preserve the lookup type, code, application and reference set identity. |
| 2 | Operation authority | Resolve ownership and field mutability against the exact FSM package and target. |
| 3 | Governance | Run Book owns handoff. Data Loader owns candidate preview and subsequent standalone approval. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| An existing code Description update is requested | Block | | The candidate changes an identity field, another business field or an unrelated row. The candidate lacks the derived US source translation or either row's nonblank exported `ChangeSinceLastRefresh`. | Carry the Description to the matched existing US source row. Preserve each exported refresh flag and all other business values. Reconcile both Description values and verify preservation of other translations after an approved import. | No |
| Another lifecycle operation or an unqualified field is requested | Block | | The controlling operation or field lacks reviewed source evidence or a governed field-specific validation decision. | Hold the affected operation and retain the evidence gap. | No |
| Multiple package entities are present | Block | | Parent linkage, duplicate identity or audit preservation cannot be verified. | Resolve exactly one record and preserve all untouched identity and context fields. | No |
| Target view or set is unclear | Block | resolve_reference_data_set | Lookup type, application or reference set is missing or ambiguous. | Obtain exact scope in the target environment. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
| --- | --- | --- | --- |
| resolve_reference_data_set | A lookup code needs a reference set in the selected target | SetCode | ora_reference_lookups.md |
