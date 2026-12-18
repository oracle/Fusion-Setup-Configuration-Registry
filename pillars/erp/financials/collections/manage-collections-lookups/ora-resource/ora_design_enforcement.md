# Collections Lookups design enforcement

Run Book owns business input/orchestration and core.data-loader owns immutable package processing, preview, approvals and every Fusion mutation. These rules do not authorize a direct write. Source IDs resolve in ora_input_validation.md.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Exact existing parent verified for this task, view695 and IEX ownership; no fixed name list |
| 2 | Eligibility | User/Extensible/System policy and selected actor privileges |
| 3 | Preservation | Complete before/after delta for requested code/translation keys only |
| 4 | Handoff | Validated immutable candidate through active Data Loader/Task Hook |
| 5 | Verify | Terminal process result and fresh exact-task saved-state reconciliation |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any request | Error |  | Different task/view, missing/foreign/unqualified parent, or definition/delete operation | Route correct setup or retain explicit unsupported capability | No silent fallback |
| Configuration | Error |  | System parent code mutation; Extensible seeded-code edit; unknown level or creator where required | Enforce task policy before packaging; FSM bypasses some Java guards | No bypass from import acceptance |
| Parent/child | Error |  | Translation keys disagree with selected code parent or language evidence | Bind all qualified parent references and exact set | Before preview only |
| Preservation | Error |  | Omitted fields, unrelated codes/types or omitted translations would change | Build narrow delta and verify untouched baseline rows | Regenerate before approval |
| Known invalid input | Error |  | Duplicate/conflicting operation, invalid/reversed date, service-owned field or invalid Y/N | Return exact field and correction | Never submit known invalid rows |
| Extensible Tag update | Error |  | Tag update requested under an Extensible parent | Only User-level parents permit Tag updates; retain allowed lifecycle operations | No bypass |
| Hard evidence | Error |  | Unresolved identity, permissions, reference set or candidate integrity | Obtain authoritative target evidence | Cannot waive hard control |
| Live candidate | Error |  | Changed bytes/context or absent governing approval | Fresh validation/design and exact candidate approval | Never replay approval or retry unknown writes |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CLOOK_DESIGN | step | 5 | design_enforcement | success->CLOOK_GATE;failure->CLOOK_ISSUES | CLOOK_DEFAULTS | stop | Every design before Core immutable preview |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: FUN_APP_GENERIC_LOOKUP::ChangeSinceLastRefresh, FUN_APP_GENERIC_LOOKUP_TRANSLATION::ChangeSinceLastRefresh, FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::LookupCode, FUN_APP_GENERIC_LOOKUP::LookupType, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag, FUN_APP_GENERIC_LOOKUP::ViewApplicationId, FUN_APP_GENERIC_LOOKUP::SetCode, FUN_APP_GENERIC_LOOKUP_TRANSLATION::Description, FUN_APP_GENERIC_LOOKUP_TRANSLATION::Language, FUN_APP_GENERIC_LOOKUP_TRANSLATION::LookupCode, FUN_APP_GENERIC_LOOKUP_TRANSLATION::LookupType, FUN_APP_GENERIC_LOOKUP_TRANSLATION::Meaning, FUN_APP_GENERIC_LOOKUP_TRANSLATION::SourceLang, FUN_APP_GENERIC_LOOKUP_TRANSLATION::ViewApplicationId, FUN_APP_GENERIC_LOOKUP_TRANSLATION::FUN_APP_GENERIC_LOOKUP.LookupType, FUN_APP_GENERIC_LOOKUP_TRANSLATION::FUN_APP_GENERIC_LOOKUP.LookupCode, FUN_APP_GENERIC_LOOKUP_TRANSLATION::FUN_APP_GENERIC_LOOKUP.ViewApplicationId, FUN_APP_GENERIC_LOOKUP_TRANSLATION::FUN_APP_GENERIC_LOOKUP.SetCode -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag, FUN_APP_GENERIC_LOOKUP_TRANSLATION::Description, FUN_APP_GENERIC_LOOKUP_TRANSLATION::Meaning -->

## Required create refresh flag

Code and explicit translation creates must serialize ChangeSinceLastRefresh=N.
A blank or other value blocks offline validation. This controlled create default
is not an editable update field; preserve existing flags during updates.
Code-only creation still emits no explicit translation rows; Fusion initialization
must be verified by fresh export before any live success claim.


## Required existing parent context for translation packages

An explicit translation create/update under an existing code requires that exact
code row in the same FSM package. The task runtime derives it from the fresh
current-data baseline when no explicit code operation already supplies it.
Deduplicate by LookupType/LookupCode/ViewApplicationId/SetCode. Preserve all
parent business values, including EnabledFlag and existing blanks; blank only
the declared audit columns. This is required transport context, not a new
business operation, default, parent creation, privilege grant or permission to
edit a service-owned field. The business preview discloses these extra rows.
Missing/mismatched parent evidence stops before output. Explicit code operations
remain subject to normal code policy; a parent context cannot override them.
Validate the exact parent row and independently reconcile parent presence and
business-value preservation. A TL-only business request is supported; a physical
translation-only package without its required parent is rejected. Scope and
write authority remain with the selected task/actor and native FSM validation.
Parent context follows exact-task hierarchy metadata and observed importer
validation. Refresh the task metadata and qualify behavior for the selected
release; no other field, parent, volume or release is qualified by this rule.
