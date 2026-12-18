# Resource Management Implementation Options Input Validation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRMIO.INPUT | step | 10 | validate_input | valid->PRMIO.REFERENCES;invalid->PRMIO.ISSUES | none | stop | Every requested enterprise options change |

## CSV Column Intent Resolution

Resolve business intent to the scoped column before its value. Accept labels,
codes, meanings, descriptions, translations and ordinary wording when context
identifies one option. Clarify conflicting choices; examples are not a closed
phrase list. The shared column EnterprisePercentage is preserved unless an
explicit coordinated enterprise target-utilization change is requested.

| CSV Column | User Intent |
|---|---|
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.EnterpriseId | Target enterprise identity from verified target context/before-state; not a requester-chosen arbitrary identifier |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.EnterprisePercentage | Enterprise target utilization percentage; preserve during unrelated changes and coordinate explicit changes with the target-utilization task |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.ProjResourcePropFlag | Notify workflow participants/requester when a resource is proposed or nominated to fulfill a request; not assignment-created notification |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.ProjResourceReqFlag | Notify staffing owner/workflow participants when a project resource request is submitted |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.ActHrsSrc | Choose actual hours from Project Costing or spreadsheet/FBDI import; this selects a source and does not execute import |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.SecResFlag | Secure resource access by managed project resource pools, or disable that resource-pool security |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.ProjAssignNotifyFlag | Notify the resource when a project resource assignment is created or adjusted |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.RequestFulfillmentMode | Choose resource-manager-only final nomination approval, or both resource manager and project manager; older UI wording distinguishes nominate-only from nominate-or-propose |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.AllowOverbookBillableAssign | Permit assignment overbooking, prevent billable overbooking, or under enhanced scheduling prevent any project-assignment overbooking |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.AvailabilityScoreSource | Calculate available capacity using billable assignments only, billable plus nonproject events, or all assignments plus nonproject events |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.ResourceRejectReasonCode | Default reason for rejecting a nominated resource; resolve current configured reason meaning/code |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.SubtractPtoAbsFlag | Subtract absences and paid time off from total utilization capacity |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.StaffOwnerFrPoolOwnerMgr | Restrict staffing owners to resource-pool owners and resource-pool managers |
| PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv.ProjResourceReqCancelFlag | Notify workflow participants when a project resource request is cancelled |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Requested change | One or more explicit option choices, target and intended enterprise | Collect only genuinely missing business choices | Clarify the option/value, not a technical implementation or internal ID | Every request | |
| Native carrier | Original task metadata and exact 14-column CSV | Supply the native source content required to construct the candidate | Use the existing task artifact/context; do not invent metadata or enterprise identity | Candidate construction | |
| Source values | Existing native row and supplied verified state when available | Do not invent absent values or require a separate optional reader | Retain existing source fields and apply the explicit requested changes | Comparison and preserving unrequested fields | |

## Native Column Contract

| Position | Field | Type | Accepted Value / Handling |
|---|---|---|---|
| 1 | EnterpriseId | long | Target enterprise identity, integer up to 18 digits; preserve verified key |
| 2 | EnterprisePercentage | decimal | Finite enterprise target percentage in 0..100; preserve unless coordinated explicit change |
| 3 | ProjResourcePropFlag | string | Y or N |
| 4 | ProjResourceReqFlag | string | Y or N |
| 5 | ActHrsSrc | string | ORA_PJR_PROJECT_COSTING or ORA_PJR_SPREADSHEET_IMPORT; maximum 64 characters |
| 6 | SecResFlag | string | Y or N |
| 7 | ProjAssignNotifyFlag | string | Y or N |
| 8 | RequestFulfillmentMode | string | N or NP; maximum 5 characters |
| 9 | AllowOverbookBillableAssign | string | Y, N or X; X is the enhanced scheduling choice, not a Boolean |
| 10 | AvailabilityScoreSource | string | BILLABLE_ASSIGN_ONLY, BILLABLE_ASSIGN_AND_NPE or ALL_ASSIGN_AND_NPE; maximum 30 characters |
| 11 | ResourceRejectReasonCode | string | Current configured eligible reason code, maximum 30 characters; optional explicit clearing needs separate semantics |
| 12 | SubtractPtoAbsFlag | string | Y or N |
| 13 | StaffOwnerFrPoolOwnerMgr | string | Y or N |
| 14 | ProjResourceReqCancelFlag | string | Y or N |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Native members | Preserve PJT_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTION.csv and ASM_SETUP_CSV_METADATA.xml; reject unsafe paths, duplicate basenames and unrequested members | FSM package | |
| Header and row width | Header is included and must match all 14 names in exact order; every data row has 14 positions; handle quoted commas with CSV parsing | CSV candidate | |
| Enterprise identity | Require agreement with the selected target/source enterprise context; never copy a seed/example ID or change an established target key silently | Carrier and comparison | |
| Boolean options | Normalize explicit yes/no, selected/unselected, true/false or on/off intent to Y/N for the seven Boolean fields; reject unsupported populated values | Boolean option requested | |
| Approver choice | N means resource manager only; NP means resource manager and project manager. Keep feature-dependent legacy wording separate from security-role provisioning | RequestFulfillmentMode requested | |
| Overbooking choice | Y permits overbooking; N prevents billable assignment overbooking; X prevents any project-assignment overbooking under enhanced scheduling. Preserve the explicit native choice and let native import enforce deployed applicability | AllowOverbookBillableAssign requested | |
| Actual-hours source | Map Costing to ORA_PJR_PROJECT_COSTING and spreadsheet/FBDI to ORA_PJR_SPREADSHEET_IMPORT; no process submission follows automatically | ActHrsSrc requested | resolve_option_domain |
| Availability score | Map the three documented choices to their exact native codes; do not coerce to Y/N | AvailabilityScoreSource requested | resolve_option_domain |
| Rejection reason | Resolve code/meaning to one current enabled effective reason; preserve supplied wording when acquisition is unavailable | ResourceRejectReasonCode requested | resolve_option_domain |
| Percentage and key datatypes | Reject nonfinite/nonnumeric percentage or noninteger enterprise key; do not round or silently replace data | Numeric carrier fields | |
| Omission and clearing | Retain unrequested existing source values and use supplied verified state when available. Blank/null is not a Boolean No; preserve source representations and native import applies its field-presence behavior | Update source preparation | |
| Duplicate rows | Coalesce identical repeated intent before serialization; conflicting rows for the same enterprise require correction rather than last-row wins | Multiple input rows | |
| Absent profile fields | The native template has no content-section/travel-section child fields; record unsupported representation rather than inventing columns or blaming customer data | Profile-section request | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Existing source provides native code | Continue | Retain that explicit representation and perform known static checks; native import is authoritative for optional membership/eligibility checks not performed | |
| Supplied verified current values all match intent | Already matches | Return the actually established no-change result; do not infer this outcome from missing evidence | |
| Required business/source value genuinely absent or conflicting | Needs input | Resolve that actual value or conflict without a separate optional-reader prerequisite | |
