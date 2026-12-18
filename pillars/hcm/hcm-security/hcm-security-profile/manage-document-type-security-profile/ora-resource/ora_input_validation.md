# Document Type Security Profile Input Validation

Evaluate Core's captured FSM source, exact task context and the update's captured
Core GET evidence. These validation rules perform no network request,
authentication, export or mutation. Acquire required evidence through the outer
[primary-key GET workflow](../references/primary-key-update.md) before preparation.

## Required Groups

| Requirement | Validation |
|---|---|
| Context | Active project, exact target, Run Book, task PER_MANAGE_DOCUMENT_TYPE_SECURITY_PROFILE and selected sequence agree with the session |
| Route | Manifest mode is FSM with empty businessObject; Core classified the captured native ZIP as FSM for this task. Product REST is read-only and scoped to update identity/reference/readback |
| Source | Native package has complete members, headers, metadata, safe paths, observation time, environment and provenance; routine current reads bind completed shared data export and FileContent |
| Business intent | Exact profile, operation, Include/Exclude intent, enabled setting and document types/countries are unambiguous; preserve unrequested values |
| Package identity | Match parent by exact Name and selections by exact parent Name + DocumentTypeName + LegislationCode. Distinguish missing columns, exported blanks and populated IDs. Do not treat GroupingKey as a PK |
| Update PK evidence | Match the Core GET's exact environment, profile and source document type/country to the baseline. Require existing selection DocTypeSecProfDocTypeId and parent DocTypeSecurityProfileId, validated parent-child ownership, complete sibling/settings evidence and supported destination reference resolution. Copy verified PKs into the native FSM cells; reject conflicts, guessed IDs and another row's keys |
| Scope | Refuse predefined-profile changes and unsupported custom View All. Preserve other profiles, sibling selections and global document types |
| Selection update | update-selection and replace-selection mean the same in-place update: retain selection/parent PKs, row count, sibling identities/business values and every unrequested setting; change only the requested reference. No addition, removal, collapse or recreation |
| Deletion | Unsupported until the model-side enhancement request is implemented. Stop before creating a delete package or submitting a write; do not invent an enhancement-request number |
| Package acquisition | Missing/stale package selects shared FSM export for native layout/baseline. Template-only cannot prove absence. Complete provider checks and immediate export approval before process creation |

Blank exported IDs alone are not a null-row error or a missing-update-contract
failure. For selection updates, obtain the real existing PKs through the declared
Core GET client and validate them with `scripts/fsm_selection_update.py` using
`--package`, `--identity-evidence` and `--output-zip` plus exact selectors.
Missing or invalid GET evidence blocks identity validation; users provide
business intent, not invented technical keys. All writes remain Core FSM imports.

For parent-setting assessment, use `scripts/fsm_package.py --operation
update-settings`. Validate Enabled as a boolean and Rule as Include/Exclude;
preserve Name, View All, every unrequested parent value and all children.
Selection resolution must be unique across countries. This updater preserves
source country and rejects an explicit different destination country. Equal source/destination
requires no import after current-state binding. Reject a destination already
selected in the same profile; do not merge rows or resolve the collision by
adding/deleting them. Validate the prepared package against both the complete
baseline and GET evidence before Core preview.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DTSP.VALIDATE | decision | 1 | validate_input | valid->DTSP.FSM_CHECK;invalid->DTSP.ERROR;unsupported->DTSP.ERROR | none | stop | Validate captured FSM package, exact context, acquired/supplied source and requested operation before any submission |
