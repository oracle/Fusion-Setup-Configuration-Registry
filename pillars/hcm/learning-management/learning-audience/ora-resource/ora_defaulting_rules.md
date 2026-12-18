# Learning Audience Defaulting Rules

These rules apply only to Manage User Groups. **Administrator Visibility** is
the only visibility input in PM chat and the task's PM intake CSV. It maps to
`visibilityAdministrator`. Its Open default is a
skill intake default, not an asserted Oracle service default.
`visibilityESS` is a separate technical field: Oracle's
[learning-organizations table documentation](https://docs.oracle.com/en/cloud/saas/human-resources/oedmh/wlflearningorganizationsf-31279.html)
describes VISIBILITY_ESS as enabling self-service users to select the group.
That source does not establish a default REST code or a visible UI control.
The supplied UI screenshot shows Administrator Visibility. Keep
`visibilityESS`, `visibilityESSMeaning` and `visibilityAdministratorMeaning`
out of the PM intake template; the two Meaning fields are response-only.

For every new group, automatically include the logged-in Fusion creator as a
manager, alongside all explicitly supplied managers. Call `person_lookup.py` with `{"current_user": true}` through the target-bound
Core-backed adapter. It reads `GET /hcmRestApi/resources/{coreProductRestApiVersion}/selfDetails`
with `fields=Username,PersonNumber`, requires exactly one complete identity,
then resolves its returned PersonNumber through the declared person-number
resolver, or uses the username resolver only if session PersonNumber is absent.
This input branch is chosen before lookup; a failed lookup never switches branches.
It resolves this session-derived identifier
on the selected target and freshly verifies PersonId with workersLov. A supplied
selfDetails PersonNumber must agree with the verified worker. The caller cannot
override the authenticated username. Keep the returned evidence private and in
memory; persist only sanitized stage/status diagnostics. Never use the OS account,
OAuth client ID, guessed username, or decoded token claims as a person identity.
If trusted session identity is unavailable, report an auth/authz blocker with the
next action to establish it; do not ask for a manager as routine creation intake.
Pass target-bound `current_user_person` evidence (`target`, `username`, resolved
`person`, `validated: true`, `source_ref`, `checked_at`) to `prepare_groups` or
`prepare_group_workbooks`. Show the derived creator manager in the load preview.
Explicit managers are additions to the creator. If the resolved creator is
already supplied as a manager, include that person only once. Never default managers on updates or removals. This is a skill default,
not an asserted backend default. Participants remain optional.

Use `ORA_NONE` as the skill's default for
missing, null or blank `visibilityESS` on new user-group POSTs on every target.
Do not ask the
user to authorize the default again. This is a user-requested workflow policy,
not an asserted Oracle service default. Validate `ORA_NONE` as enabled and
effective through the selected target's `ORA_WLF_ORG_ESS_VISIBILITY` lookup
for each creation run before supplying `ess_default`. Preserve explicit ESS
values and omitted PATCH fields.

## Standard Defaults

For a new group POST, `prepare_groups` also applies `apply_processing_start`:
when `reconcileStartDate` is missing, null or blank, capture one current UTC
timestamp during preparation and include it in the source and approval. This
matches the UI creation behavior. Preserve explicit start/end dates; do not
default an end date or change omitted PATCH fields. Reuse the captured timestamp
through submission rather than recalculating it after approval. Require the
field in current loader metadata; an absent field is a registration mismatch.
This establishes a processing start, not proof that an ESS worker selected the
group or that reconciliation completed.

| Task Code | Task Name | Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|---|---|
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | visibilityAdministrator | ORA_OPEN (Open) | New root POST with missing, null or blank Administrator Visibility after the nonblocking intake question or in the PM intake CSV; disclose Open in preview. On PATCH omission means preserve, never reset | No; honor explicit Open or Private, and reject invalid values |  |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | visibilityESS | `ORA_NONE` on every target after current lookup validation | New root POST with missing, null or blank value. The skill supplies default authority; do not ask for environment-specific authorization. Retain current lookup-validation evidence. If evidence is unavailable, perform the declared lookup; missing, disabled, ineffective or inaccessible values block preparation. On PATCH omission means preserve | No; resolve explicit self-service selection intent independently | resolve_learning_organization_ess_visibility |

Run `scripts/user_group_validation.py`'s `apply_visibility` via the preparation
adapter for deterministic default handling. Its `ess_default` input is an
internal adapter result, not a customer intake value or a waiver. Missing or
invalid evidence blocks final loader artifact publication; it does not prevent
generating or reading the separate PM source template through
[`../scripts/user_group_intake.py`](../scripts/user_group_intake.py).
The skill supplies default authority for every target. `apply_visibility` requires `ess_default.code` to equal `ORA_NONE`,
`validated: true`, the current target, and a retained lookup `source_ref`.
Missing evidence requests the declared lookup, never another default-authority
question. This policy does not waive enabled/effective validation, live loader
validation, preview or submission approval.
Keep defaults and their reasons in the normal preview. Ask “Administrator
Visibility: Open or Private? I’ll use Open if you leave it unspecified.” once for
all groups; do not repeatedly pause for omitted answers. The recorded UI POST's
explicit `ORA_NONE` value is not evidence of an Oracle service default.


Preserve explicit ESS values and validate them through
`resolve_learning_organization_ess_visibility`. Explicit values do not establish
omitted-value behavior or current lookup validity. Analysis selection and Private
administrator visibility do not imply an ESS fallback, priority or reconciliation
date. Do not ask a second intake visibility question.

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | LUG.APPLY_DEFAULTS | step | 15 | apply_default | applied->LUG.RESOLVE_REFERENCES;not_applicable->LUG.RESOLVE_REFERENCES;blocked->LUG.HANDLE_ERROR;failure->LUG.HANDLE_ERROR | LUG.VALIDATE_INPUT | stop | Apply create-only visibility defaults. Include the verified logged-in creator on every create alongside explicit managers, deduplicating the creator. Require resolved identity before preparation. Preserve explicit choices and omitted update fields. Default missing ESS to ORA_NONE on every target without asking again; missing current target lookup validation blocks preparation and requires the declared lookup |
