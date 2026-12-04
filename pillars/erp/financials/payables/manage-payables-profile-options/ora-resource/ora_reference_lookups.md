# Manage Payables Profile Options Reference Lookups

These read-only resolvers delegate to Apps Common Profile Options. Run only
the applicable rows; skipped rows contribute the normal resolved outcome.

## Source Authority

- [Apps Common Profile Options](../../../../../../core/fusion-api/apps-common/profile-options/SKILL.md) owns the REST execution contract.
- [Core profile-options reference](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md) owns the resource, key, scope, and response contracts. Load it before these resolvers; the section links below select its applicable operations.
- Task identity comes from the enclosing generated task manifest and knowledge/setup-task-catalog/effective/setupTasksAll.json.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| read_payables_profile_service_metadata | Core needs service metadata to validate or discover the configured-value contract | Target environment and the selected core workflow | Delegate the metadata read in [Manage Configured Profile Option Values](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#2-manage-configured-profile-option-values) | Service metadata returned by core for the selected operation | Use the selected environment's core service; metadata discovery does not establish profile membership or grant write permission | profile_service_metadata: returned service metadata | Failed discovery: preserve the core diagnostic and stop the affected contract validation; do not invent a replacement contract. |
| read_payables_profile_definition | A definition read or configured-value request | Target environment and exact ProfileOptionName supplied for the requested Payables task | Delegate the definition read or required finder in [Manage Configured Profile Option Values](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#2-manage-configured-profile-option-values) | Exact definition and, for configured-value requests, requested-level capability evidence exposed by core | Match the exact requested profile using core's identity contract; preserve the requested Payables task context | profile_definition: returned definition; profile_level_capabilities: returned capabilities when applicable | No definition: unresolved; stop before handoff. Inconsistent or ambiguous identity: unresolved; require the exact profile code. |
| read_payables_scoped_profile_value | Before a configured-value handoff when the definition has resolved, including requests with no create/update choice; after a core mutation for saved-state verification | Target environment, exact ProfileOptionName, requested level and scope identity accepted by core | Delegate the read in [Level-Specific Child Resources](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#level-specific-child-resources), using its linked Site, Product or User guidance | Configured value and scope identity returned by core | Match the exact profile and requested scope under core's resource-key contract | current_scoped_value: returned configured value; scoped_value_exists: whether the exact child record exists; scoped_value_item: returned item identity and link | Before handoff, confirmed existence or absence resolves the lookup and permits operation selection; dependency validation preserves explicit restrictions. After delete, absence verifies the same target; after other writes, require the intended saved value. Ambiguous identity or a failed read: unresolved. |
| resolve_payables_profile_user_guid | PPO.CREATE_IDENTITY: requested level is User, and either selected create has confirmed child absence or User create-or-update is explicitly requested | Target environment and exact requested UserName | Delegate user identity resolution in [User-Level Read, Create, and Update](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#user-level-read-create-and-update) | User identity evidence resolved by core; retain its representation without inventing response property names | Use core's documented User identity match and create-body contract | user_guid: core-resolved user GUID; user_create_level_value: core-resolved create identity | Missing or ambiguous identity: unresolved; stop before handoff. Follow the core identity correction path. |
| read_payables_effective_session_value | An effective-session read or effective-value verification is requested | Target environment, authenticated session, and exact requested ProfileOptionName | Delegate [Read Effective Profile Values](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#1-read-effective-profile-values) | Requested effective value and resource identity returned by core | Select only the requested profile in the authenticated session; follow core's effective-resource identity rules. This does not verify an arbitrary requested user's effective value | effective_session_value: returned effective value; effective_value_item: returned effective-resource identity | Missing or ambiguous evidence: unresolved; report the requested observation as unavailable and do not substitute a configured row or change its existence state. |

Values to Fill are task handoff labels, not additional core response properties.
Populate them from the evidence actually returned by core.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A lookup is applicable | Use the standard Fusion actor gate and scope for selfDetails and the profile request; the Lookups BOSS reference exception is not applicable. Delegate the read to core.fusion-api.apps-common.profile-options with the supplied target and exact identifiers; reuse its client and return sanitized evidence. |
| Definition capability fields differ from the names described in Core's reference | Use Core's metadata read to identify the target service's capability representation. When metadata exposes profileOptionLevels, have Core read or expand that child and match the exact requested level. Retain the returned enabled/updatable evidence; missing flattened parent fields alone do not mean the level is disabled. Missing, ambiguous or conflicting capability evidence remains unresolved; never invent flags or infer permission. |
| The same preflight evidence is already available for the unchanged request | Reuse it across the task nodes and core handoff. Refresh through core after a mutation, a changed target or scope, or when its preflight requires current evidence. |
| A lookup condition does not apply | Skip that row and record the condition; continue with the resolved outcome when all applicable rows resolve. |
| A request prepares/sets a supplied value without choosing create or update | Pass the exact scoped-read evidence to PPO.SELECT_OPERATION; an error or ambiguous result cannot select create. |
| Operation selection makes a User create identity necessary | Run the User GUID resolver at PPO.CREATE_IDENTITY for selected User create with confirmed absence, or explicit User create-or-update. An existing child for create-only needs no GUID read; dependency validation blocks that request. |
| A scoped value does not exist for create | Preserve the resolved absent state so the core provider can select its documented create operation after the later design and approval gates. |
| User create-or-update is explicitly requested | Preserve the existing or absent state and the intended value; resolve the User identity required by core's documented form. Do not select this operation for a create-only or update-only request. |
| Before handoff, a requested update or delete has a confirmed absent scoped record | Return resolved absence to the dependency node, which blocks the requested operation with missing-record diagnostics. |
| After an approved delete, the exact child record is absent | Return resolved absence as saved-state verification; do not rerun the pre-delete existence requirement. |
| Effective and configured values differ | Keep both observations separate; effective session precedence does not redefine the requested scoped record. |
| A resolver encounters a provider error or ambiguous identity | Return unresolved with the resolver and safe diagnostic evidence to PPO.ERROR. A 404 from user identity resolution or an unverified endpoint does not establish a missing user or configured assignment. |

PPO.LOOKUPS runs applicable metadata, definition, scoped-state and optional
effective-session reads. It does not run the User GUID resolver. Operation
selection is local evaluation of this evidence; PPO.CREATE_IDENTITY then runs
the conditional User GUID resolver. Re-evaluate this sequence if core requires
fresh evidence; a changed selection requires a refreshed preview and approval
before a write.

## Operation Selection

Preserve the optional requested operation separately from selected_operation.
Both are task handoff labels. Supply selected_operation as the operation in the
core request; do not add fields to core REST bodies.

| Result Category | Condition | What Happens |
|---|---|---|
| selected | A definition, configured-value or effective-session read is requested | Select view and retain the requested read scope; no create/update choice is needed. |
| selected | An explicit supported write operation or restriction is supplied | Retain that operation; dependency validation applies its existence requirements. |
| selected | Prepare/set intent has no operation restriction and the exact configured child exists | Select update, including when the current value is blank; record the existence evidence. |
| selected | Prepare/set intent has no operation restriction and exact child absence is confirmed | Select create; record the absence evidence. |
| unresolved | Scoped state is failed, denied, ambiguous or otherwise unverified, or no supported action can be selected | Preserve the diagnostic and stop; an unsuccessful read is not absence. |

Selecting create or update from state does not select the User create-or-update
form. That form retains its separately requested intent. A blank or omitted
desired value never selects delete.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PPO.LOOKUPS | step | 2 | reference_lookup | resolved->PPO.SELECT_OPERATION;unresolved->PPO.ERROR | PPO.INPUT | stop | Read applicable metadata, definition, configured scope and optional effective-session evidence through the standard Fusion actor gate after input validation; BOSS reference routing is not applicable |
| PPO.SELECT_OPERATION | step | 3 | evaluate_result | selected->PPO.CREATE_IDENTITY;unresolved->PPO.ERROR | PPO.LOOKUPS | stop | Select the operation from the Operation Selection table using prior-node scoped-state evidence and any explicit restriction |
| PPO.CREATE_IDENTITY | step | 4 | reference_lookup | resolved->PPO.DEPENDENCIES;unresolved->PPO.ERROR | PPO.SELECT_OPERATION | stop | Run resolve_payables_profile_user_guid when its selected-operation condition applies; otherwise record the skip and continue as resolved |
