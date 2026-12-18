# Learning Audience Dependency Readiness

HCM Filtered Lists belongs to the HCM Tool handoff. The
current catalog identifies that owning area as Learning Management HCM Tool
(ORA_LEARNING_MANAGEMENT_HCM_TOOL), separate from Learning Audience
(ORA_LEARNING_AUDIENCE); do not add its tasks to this skill.
The provider was described as manual with an unresolved REST resource; that
historical description is not a live readiness check. Catalog membership alone does
not resolve the existing dependency contracts or authorize a new execution route.
Keep the existing resolver names and readiness gates below; lookup mechanics
belong exclusively to ora_reference_lookups.md.

correction: the earlier blanket user-group
prerequisite does not apply to direct-person criteria. Evaluate the selected
operation's criteria in both managerCriteria and participantCriteria. A person
reference must still pass its documented person-reference validation (ID, number, Username or name); no
provider readiness is inferred from that validation. Mixed criteria retain the
provider check for any filtered-list-dependent source. Unknown source semantics
must be clarified, not classified as Not applicable. This correction does not
change Manage Learning Audience Criteria or waive other execution gates.

Analysis contract: a participant with
sourceType ORA_ANALYSIS and reportName does not depend on HCM Filtered Lists.
Treat this declared shape like direct-person criteria for this dependency only;
other report types, manager Analysis and provider-dependent sources are not
covered by the exception.

Apply conditional rules to the captured request. A complete rule registry does
not assert live provider readiness. For filtered-list selection, the declared
name lookup establishes existence, scope and Active status; independent mapping
evidence establishes sourceId. There is no separate provider-health check.
Direct-person and Analysis criteria skip this dependency without a waiver.

## Dependency Rules

| Task Code | Task Name | Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA | Manage Learning Audience Criteria | lac_filtered_lists | HCM Filtered Lists Foundation Skill | Yes | Every audience-criteria implementation request | Unsupported operation | No approved criteria-definition execution contract in this release | verify_audience_filtered_list_provider | Taxonomy names this shared prerequisite | Return unsupported for definition mutation; preserve the request for the owning workflow | No mutation; obtain provider definition semantics and operation contract before enabling |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | lug_filtered_lists | HCM Filtered Lists Foundation Skill | Conditional | Any requested managerCriteria or participantCriteria source depends on HCM Filtered Lists, including mixed person and filtered-list criteria or mixed Analysis and filtered-list criteria | Conditional validation | Complete target-bound list lookup and independently verified criterion sourceId mapping | verify_user_group_filtered_list_provider | Only provider-dependent criteria require this shared prerequisite | Reuse the declared list-name resolver; no extra provider-health service or blanket waiver is required | Resolved list identity and sourceId mapping; block selected filtered-list rows if either is unavailable |

## Dependency Classification

| Task Code | Task Name | Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|---|---|
| CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA | Manage Learning Audience Criteria | Blocked | Provider authority, resolver or evidence contract is unresolved | No; complete the provider contract and recompile first |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Not applicable | No criteria are requested, or every requested managerCriteria and participantCriteria row is either a direct-person ORA_PERSON reference or a participant ORA_ANALYSIS/reportName criterion with no filtered-list dependency | No filtered-list lookup; continue applicable person, Analysis input, visibility, duplicate, loader, privilege and approval checks only after the normal plan gate passes. This is not provider-ready evidence |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Missing | A requested source depends on HCM Filtered Lists and provider authority, resolver or evidence contract is unresolved | No affected lookup/create; ask for the applicable provider information, preserve completed work, and resume after it is supplied |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Missing | The dependency of any requested criterion source is unknown | Ask for the source type and its authoritative semantics; do not infer Not applicable, invent a source code, or treat ORA_PERSON or ORA_ANALYSIS rows as exempting other rows |

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA | Manage Learning Audience Criteria | LAC.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | ready->LAC.CHECK_DESIGN;blocked->LAC.HANDLE_ERROR | LAC.RESOLVE_REFERENCES | stop | Assess same-task provider evidence against the completed dependency contract |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | LUG.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | ready->LUG.CHECK_DESIGN;blocked->LUG.HANDLE_ERROR | LUG.RESOLVE_REFERENCES | stop | Assess source applicability across both criteria roles; Not applicable passes only this dependency for direct-person, participant ORA_ANALYSIS/reportName or no-criteria requests. Provider-dependent sources require completed readiness evidence; unknown sources return Missing |


## Existing filtered-list mapping (v1)

Apply the [source-backed filtered-list contract](../references/filtered-list-source-contract.md). It supersedes
older statements below or above that ListId-to-sourceId equivalence is unknown
or requires independent per-run proof. Resolve the unique active list on the
selected target, then map sourceId=ListId through the shared preparation helper.
Use the target-observed versioned resources or runtime hcmLists collection.
Preserve all live schema, registration, duplicate, approval and readback checks.
