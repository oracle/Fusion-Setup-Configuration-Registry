# Input Validation

The selected project and registered environment supply runtime context. The
operator's request supplies the desired operation and value.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target | One registered fusion_environment_context and one selected project_context | Block | Resolve through the routed FSCR project workflow | Every request | |
| Intent | operation: view or set | Derive view when allow_future_people is omitted and set when it is explicitly supplied | Clarify ambiguous or contradictory intent | Every request | |
| Requested value | allow_future_people: Yes, No, Y or N | Block an explicit set | Ask whether to allow future-dated people as project members | Set request | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Explicit set with a valid value | Accept the value and pass it to the normalization rule | Set request | |
| Explicit set without a value, or blank, null, other codes, numbers or booleans | Block as missing or invalid. Blank does not mean No. | Set request or supplied value | |
| View with a supplied value | Block contradictory intent | View request | |
| Multiple targets or unsupported inputs or operations | Block. Accept one fixed profile and SITE scope and a view or set request. | Every request | |

## Result Classification

| Situation | What Happens |
|---|---|
| View with a verified saved value or verified absence | Return the configured value or report that the Site value is unconfigured |
| Explicit set with the same existing code | Return a verified no-op without checking write capability |
| Explicit set with a different existing code | Continue to PATCH capability validation |
| Explicit set with verified absence | Report that this release requires an existing Site row and stop before preview |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFFUTURE.VALIDATE_INPUT | step | 1 | validate_input | valid->PJFFUTURE.READ_PROFILE;invalid->PJFFUTURE.HANDLE_ERROR | none | stop | Validate the fixed scope, project and direct profile operation |
| PJFFUTURE.CLASSIFY_REQUEST | decision | 9 | evaluate_result | view->PJFFUTURE.VIEW_READY;noop->PJFFUTURE.NOOP_READY;update->PJFFUTURE.READ_PATCH_CAPABILITY;blocked->PJFFUTURE.HANDLE_ERROR | PJFFUTURE.ENFORCE_DESIGN | stop | Classify the validated intent against the verified Site baseline |
