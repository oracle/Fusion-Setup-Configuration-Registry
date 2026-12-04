# Manage Funds Capture Profile Options Dependency Readiness

This node evaluates evidence produced by the lookup nodes. It
does not create a profile definition, alter level capabilities, or submit a
configured-value mutation.

## Source Authority

- [Apps Common Profile Options](../../../../../../core/fusion-api/apps-common/profile-options/SKILL.md) owns the REST execution contract.
- [Core profile-options reference](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md), sections 1 and 2, supplies effective-session reads, configured record identity, and the User create GUID dependency.
- Resolver mechanics belong exclusively to ora_reference_lookups.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact profile definition | For definition reads and configured-value requests, consume the resolved definition and applicable level capabilities. |
| 2 | Requested configured scope and selected operation | For configured-value requests, consume the existing or confirmed absent scoped-record state and selected operation, preserving explicit restrictions. |
| 3 | User create identity | For selected User create with confirmed absence, or explicit User create-or-update, consume the identity required by the core User contract. |
| 4 | Requested effective-value evidence | When applicable, keep authenticated-session evidence separate from the configured scoped value. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| profile_definition | Exact requested profile definition | Conditional | Definition read or configured-value request | Verify | Prior-node provider evidence | read_funds_capture_profile_definition | The definition is the requested result or the parent of the configured value | Supply the exact profile code if the definition cannot be resolved; this task does not create the definition | profile_definition; profile_level_capabilities |
| configured_scope | Exact configured scoped-value state | Conditional | Before a configured-value request handoff | Verify | Prior-node provider evidence | read_funds_capture_scoped_profile_value | The provider must distinguish an existing scoped record from an absent one before the selected operation | Selected create requires absence; selected update and delete require the exact current record. View and explicit User create-or-update accept either state. Post-delete absence is separate saved-state verification | scoped_value_exists; current_scoped_value; scoped_value_item |
| user_create_identity | Resolved User create identity | Conditional | Requested level is User, and either selected create has confirmed child absence or User create-or-update is explicitly requested | Verify | Prior-node provider evidence | resolve_funds_capture_profile_user_guid | The selected operation must satisfy the [core User identity contract](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#user-level-read-create-and-update) | Supply the exact UserName if core identity resolution fails | user_guid; user_create_level_value |
| effective_session_evidence | Effective authenticated-session value | Conditional | A view requests the effective value, or the core workflow requests effective-value verification | Verify | Prior-node provider evidence | read_funds_capture_effective_session_value | Session-effective evidence answers a different question from the configured-value read | Retain the requested verification result separately from the configured value | effective_session_value; effective_value_item |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | All applicable evidence exists and scoped-record existence satisfies the requested operation | Consume prior-node lookup evidence; no dependency creation or mutation |
| Satisfied | A conditional dependency does not apply to the requested operation or level | Skip that dependency and continue through the normal satisfied outcome |
| Blocked | An applicable definition or user create identity is unresolved | Return to error handling; no definition or user creation |
| Blocked | A value-setting request still has no selected create/update operation because scoped state is unresolved | Preserve the read diagnostic; do not choose an operation from an error or ask the user to guess the record state |
| Blocked | Before handoff, create-only has an existing exact scoped record | Report the existing record and stop; preserve create-only intent without selecting update or create-or-update |
| Blocked | Before handoff, update or delete has no exact current scoped record, or its identity is ambiguous | Return to error handling; do not substitute create or choose another scope |
| Blocked | Requested effective-value verification remains unresolved | Return the missing verification evidence; do not substitute a configured-value observation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FCP.DEPENDENCIES | step | 5 | resolve_dependency | satisfied->FCP.DEFAULTS;blocked->FCP.ERROR | FCP.CREATE_IDENTITY | stop | The selected operation and applicable core lookup evidence have resolved |
