# HCM Groups Dependency Readiness

Sources: HCM Groups Technical Design Document for FSCR, version 3, updated 18 November 2026; static time-ui baseline 9a641bcef237c879bc03ca245c2c4e73972e4378. Hand-Authored-HCM-Groups.txt is the developer-supplied field/section brief. UI observations are source facts, not tenant-tested API contracts. The original design-source baseline supplied no current-release public Oracle documentation or live Fusion metadata; runtime must verify reconstructed paths and the operation-specific provider contract. Later authoring amendments are identified below.

Lookup definitions and transport details belong exclusively to ora_reference_lookups.md. Dependencies below reference those resolver names. No missing related setup is created by this task.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 0 | Release then feature availability | Require comparable current environment release 27B or later through resolve_hcm_groups_release_support, then verified ORA_HWM_HCM_GROUP_REDWOOD_PAGE_ENABLED through verify_hcm_groups_feature_enabled before other task processing. Missing/uncomparable release and unverified feature block; recheck on resume or changed context |
| 1 | Confirmed service metadata | Resolve the selected environment and read contracts before any reconstructed lookup |
| 2 | Existing group and lookup options | Establish current state and validate status, type and condition |
| 3 | Referenced groups, value sets and saved rule | Resolve exact selected identities only when the definition uses them |
| 4 | Direct backlinks | For edits, obtain complete evidence for the direct two-group loop check; do not claim recursive cycle validation |
| 5 | Create reuse-or-create decision | After supplied references are normalized, complete the ordered candidate search. Reuse ends with a verified unchanged existing identity; a new create requires complete no-match or explicit Create New and a unique name before provider preparation |
| 6 | Operation-specific provider contract | For parent deletion verify the exact persisted target, current parent DELETE/loader support and applicable returned restrictions before HGR.IDS; for create/update validate current actions, key fields, numeric format/precision, hierarchy and applicable persisted identities. Generate local create correlations under HGR.IDS without a separate substitution-proof prerequisite |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| HGR.DEP.METADATA | Service contract | Yes | Any Fusion evidence lookup | Verify | Runtime-selected Fusion environment; source URL templates plus provider-confirmed deployed resource metadata | verify_hcm_group_service_metadata | Reconstructed paths must be checked before they are used | Resolve the host through the active core workflow and validate each required advertised read contract; stop on mismatch | Confirmed metadata |
| HGR.DEP.DELETE_IDENTITY | Exact parent deletion target | Conditional | Entire-group deletion | Verify | Fusion exact-name match or supplied persisted parent ID | resolve_hcm_group_delete_identity | A name or local key cannot be used as persisted deletion identity | Resolve exactly one target and stop on ambiguity or mismatch | Persisted parent GroupId |
| HGR.DEP.DELETE_CONTEXT | Current parent deletion eligibility | Conditional | Entire-group deletion | Verify | Fusion selected parent record | load_hcm_group_context | Deletion uses its own HXT eligibility, not the normal-save legacy/archive guards | Verify exact ID/name and ApplicationUsageCode; preserve current returned restrictions for design review | Verified parent context |
| HGR.DEP.DELETE_USAGE | Time Profile usage | Conditional | Entire-group deletion | Lookup | Complete timeProfiles and profileAssignments coverage | check_hcm_group_time_profile_usage | Identify consuming profiles before deletion | Display every matching profile and assignment start/end date, including future assignments; matches or unresolved reads block deletion | Target-bound used/unused/unresolved result and coverage evidence |
| HGR.DEP.CREATE_CHOICE | Ordered create candidate search and explicit choice | Conditional | Create; skip ordinary update and deletion | Lookup | Complete live hcmGroups parent collection and supported detail/child evidence matched against original supplied business criteria | search_hcm_groups_for_reuse | Candidate discovery must not silently create, reuse or update a group | Show every match from the first successful phase and wait for a selected existing group or Create New. Complete no-match allows normal create; an empty non-name fallback is not an equivalent match | Search phase, full candidate set and bound decision or complete no-match evidence |
| HGR.DEP.REUSE_IDENTITY | Current selected reuse identity | Conditional | Create explicitly chooses Reuse Existing | Verify | User-selected candidate persisted GroupId and current Fusion parent | load_hcm_group_context | Reuse is an unchanged existing identity, not a create or update | Recheck the selected ID/name before returning; no generated keys, mutation or submission | Verified persisted GroupId and current group details |
| HGR.DEP.CURRENT | Current group and complete membership snapshot | Conditional | Existing-group update or review | Verify | Fusion selected GroupId and all current includedGroups pages | read_current_hcm_group_rows | Child reconciliation needs stable existing identity and a complete snapshot | Read the selected parent and every child page; omission is not deletion | Current group and keyed child snapshot |
| HGR.DEP.GROUP | Included group | Conditional | Type is Group | Lookup | Fusion group LOV | resolve_included_hcm_group | Group row must reference an existing selection | Provide an unambiguous selected group identity | IncludedGroupId and display name |
| HGR.DEP.VALUESET | Included value set | Conditional | Type is Value Set | Lookup | Fusion value-set LOV | resolve_included_hcm_value_set | Value-set row must reference an existing selection | Provide an unambiguous selected value-set identity | IncludedGroupId and display code |
| HGR.DEP.RULE | Saved evaluation rule | Conditional | Existing saved-rule reference supplied | Verify | Fusion saved rule; creation/editing of criteria is explicitly deferred | verify_saved_hcm_group_rule | A rule summary without a saved ID is insufficient | Provide an existing saved rule ID; do not create or modify a rule in this task | Verified rule summary |
| HGR.DEP.BACKLINK | Referenced-group definitions | Conditional | Editable existing group references another group | Verify | Fusion includedGroups evidence | read_hcm_group_backlinks | Reject documented direct two-group loops | Supply complete readable dependency evidence; longer-cycle validation remains a source limitation | Direct backlink result |
| HGR.DEP.ID_CONTRACT | Operation-specific identity and provider contract | Yes | Parent or includedGroups mutation preparation | Verify | Current exact hcmGroups provider metadata and service contract; persisted parent for delete/update and user-directed local new-record key strategy only for creation | review_hcm_groups_dataloader_metadata | Delete, persisted identities and local create keys have different contracts | Confirm parent DELETE and loader delete representation with persisted GroupId for parent deletion. For create/update verify current actions, key fields, numeric format/precision and hierarchy; validate generated local correlations under HGR.IDS and retain persisted update IDs. No separate key-substitution proof is required | Reviewed operation, keys and applicable restrictions |

Parent deletion does not add, update or reconcile children. Its applicable dependencies are HGR.DEP.DELETE_IDENTITY, HGR.DEP.DELETE_CONTEXT, HGR.DEP.DELETE_USAGE, HGR.DEP.METADATA and HGR.DEP.ID_CONTRACT above. Skip membership reference, rule and backlink checks intended for definition saves. Run check_hcm_group_time_profile_usage before preparation and resumed submission; any matching assignment or unresolved coverage blocks deletion. A complete no-match covers Time Profiles only; other usage/dependency restrictions and backend rejection remain authoritative. Do not claim a group is unused, invent an endpoint, or remove profiles, calendars, child rows or other group references to force deletion. Preserve any dependency rejection returned by the approved provider.

Create candidate handling is resolved before HGR.DATALOADER_METADATA and HGR.IDS. The reuse branch ends at HGR.REUSED and does not enter mutation preparation; only a new-create branch reaches HGR.DEPENDENCIES. Existing update and deletion dependencies retain their current applicability.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | All applicable required evidence was verified under the declared workflow | No create; continue to policy gates |
| Lookup | A documented identity/evidence resolver is required | Read-only lookup only through the active workflow |
| Blocked | Authority, metadata, identity or completeness remains unresolved | No substitute route or implicit dependency creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HGR.DEPENDENCIES | step | 130 | resolve_dependency | satisfied->HGR.IDS;blocked->HGR.ERROR | HGR.DATALOADER_METADATA | stop | Evaluate applicable references, current action/key metadata, numeric format/precision, hierarchy and persisted update/delete identity evidence. Local create correlations use the authored HGR.IDS strategy without an additional substitution-proof gate; other skipped or unresolved evidence cannot satisfy an applicable dependency |

## Reviewed Authoring Sources

- User-approved reuse-or-create authoring prompt, 20 November 2026; Time Device Event Mapping Sets supplies the ordered-search/choice workflow precedent. Existing HCM Group reference resolvers normalize supported membership criteria; no missing Group or Value Set is created automatically.

- HCM Groups technical design, version 3, static source baseline 9a641bcef237c879bc03ca245c2c4e73972e4378; source limitations are preserved.
- Hand-Authored-HCM-Groups.txt supplied in this chat.
- User-requested Time Profiles review: pillars/hcm/workforce-time-management/time-and-labor-foundation/time-profiles/ora-resource/ora_input_validation.md (explicit clear/omission and metadata preflight), ora_reference_lookups.md (runtime host, Common Lookup delegation and Group LOV), and ora_error_handling.md (provider ownership and uncertain results).
- Current core/data-loader/SKILL.md and references/task-rule-registry-execution.md are authoritative for captured-source Task Hook input, provider preparation, approval, submission and status boundaries.
- User's updated scope decision: core group create/update/delete, membership rows and existing saved-rule references; defer archive/restore, criteria generation and ESS refresh. Time Profiles' profile-specific field, effective-date, history and assignment contracts are not copied.
- User-authorized parent-deletion amendment, 20 November 2026: support entire HXT group deletion through core.data-loader after exact persisted identity and current DELETE/provider checks. User supplied hcmGroups/{GroupId}; existing technical design R6 and state-action evidence describe HXT delete, no body, no explicit concurrency header, and dependency-specific backend rejection. Captured deployed OpenAPI advertises parent item DELETE; runtime must recheck live metadata. This authoring change performs no Fusion operation.
