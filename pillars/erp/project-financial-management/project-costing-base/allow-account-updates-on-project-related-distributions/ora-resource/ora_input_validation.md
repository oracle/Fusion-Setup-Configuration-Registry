# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | operation=view, set, remove_user_override, export, validate, or import | Stop before preview or action | Select one supported operation | Every run | |
| Fixed task identity | task_code=PJC_ALLOW_UPDATE_OF_ACCTS_PROJECT_DISTRIBUTIONS_PROFILE_OPT | Stop before preview | Use the enclosing catalog-backed task identity | Every run | |
| Fusion environment | fusion_environment_context | Stop before lookup, preview, or execution | Select one configured environment | Every external operation | |
| Scope | profile_level=SITE or USER | Stop before a change preview | Select one supported scope | Set or User removal | |
| Desired value | desired_account_override_setting=enable or disable | Stop before Set preview | Ask for an explicit setting | Set | |
| Target user | exact target_user_name | Stop before preview | Supply the registered Fusion UserName | USER Set, User removal, or User view | resolve_target_profile_user |
| Exact approval | Approval matching environment, operation, profile, scope, identity, current state, proposed effect, and User fallback when removing | Stop before mutation | Display exact preview and obtain fresh approval | Immediately before delegated execution of a changed request; not read-only preview | |

## Operation Applicability

Select the requested operation first. View reports the exact observed values,
verified configured-value absence and capability flags without a desired value,
management privilege or mutation approval. Failed, incomplete, ambiguous or
wrong-target reads remain blockers, never proof of absence. Writable capability
and exact change approval apply only to a proposed mutation. Export, validate
and import follow the manifest's FSM workflow and its own inputs and gates.

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Set or existing-override removal, and profile/requested level resolve as enabled and updatable | Satisfied | Continue to identity and design gates | resolve_account_override_profile |
| User operation and exactly one target UserName/UserGuid resolves | Satisfied | Continue to exact User-state review; preview only a changed operation | resolve_target_profile_user |
| User identity is absent, ambiguous, approximate, or unreadable | Blocked | Stop; do not select a different user | resolve_target_profile_user |
| Set value already matches, or removal target is verified absent | Satisfied | Return verified no-op without mutation | resolve_account_override_profile |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Fixed profile | Require PJC_ALLOW_ACCOUNT_OVERRIDE; reject caller override | Every run | |
| Scope | Require SITE or USER; reject PRODUCT | View, Set, or remove_user_override | resolve_account_override_profile |
| Set mapping | Map enable to Y and disable to N only | Set | |
| Blank/null value | Reject; never interpret as No or removal | Set | |
| Site UserName | Reject nonblank target_user_name at SITE | Site operation | |
| User removal | Require USER and no replacement value | remove_user_override | resolve_target_profile_user |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCAO.VALIDATE_CONTEXT | step | 1 | validate_input | valid->PJCAO.READ_PROFILE;invalid->PJCAO.ERROR | none | stop | Before review, preview, export, or execution |
