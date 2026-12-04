# Project Class Category Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and identity | Create only after proven absence; hold existing-row writes and unsupported surfaces |
| 2 | Hierarchy | Require all codes, unique code/set keys, exact parents and resolved sets |
| 3 | Category policy | Validate final flag combinations and accounting-source date ranges |
| 4 | Native package | Preserve metadata/headers, explicit defaults and complete requested creates |
| 5 | Owning execution | Return validation to immutable preview and normal runbook/Data Loader approval |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Scope | Blocker | inspect_project_class_category_artifacts | Existing category or update, rename, retire/reactivate, null-clear, delete, set replacement/removal, association, translation or DFF request | Hold these operations for a separately verified and approved contract | No implicit upsert or scope conversion |
| Accounting source | Blocker | inspect_project_class_category_artifacts | AutoaccountingFlag Y with MandatoryFlag or PickOneCodeOnlyFlag other than Y | Supply both required Y flags explicitly | No silent override |
| Accounting source import limitation | Blocker | inspect_project_class_category_artifacts | AutoaccountingFlag Y and final AllTypesValidFlag N, whether explicit or defaulted | The combination is allowed in the UI, but the tested FSM import changed N to Y; hold until this route is verified to preserve N | Do not silently change the value or substitute another route |
| Accounting dates | Blocker | inspect_project_class_category_artifacts | A requested accounting-source range overlaps another exported accounting-source range | Use a nonoverlapping range; never modify the existing category | No automatic deactivation |
| Percentage flags | Blocker | | Total100PercentFlag Y with AllowPercentFlag N | Use compatible supplied flags; default N/N otherwise | No silent reset |
| Hierarchy | Blocker | resolve_project_class_code_sets | Duplicate code names in the category, duplicate code/set keys, missing set, mismatched parent or conflicting SetName | Provide complete unique requested hierarchy with exact resolved sets | No passing-subset import |
| Package | Blocker | inspect_project_class_category_artifacts | Missing/extra/unsafe members, changed metadata/headers, unknown columns, internal IDs, translation rows, nonblank DFF cells or existing-row mutations | Retain the five native CSV members and metadata; include only approved new rows | No schema invention |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_project_class_category_artifacts | Scope, accounting dates and package | Exact absence, native schema, baseline and accounting ranges | ora_reference_lookups.md |
| resolve_project_class_code_sets | Code/set hierarchy | Unique canonical set codes/names | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFCC.DESIGN | step | 60 | design_enforcement | passed->PJFCC.HANDOFF;blocked->PJFCC.ERROR | PJFCC.DEFAULTS | stop | Enforce every applicable design rule before immutable preview |
