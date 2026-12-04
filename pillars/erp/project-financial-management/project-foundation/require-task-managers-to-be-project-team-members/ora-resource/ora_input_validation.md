# Input Validation

The approved runbook request is the authority for supplied intent and target
selection. These are input-shape checks, not live evidence of profile state.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target | One registered fusion_environment_context | Block | Resolve the selected project environment or ask for the exact target | Every request |  |
| Intent | Operation view or set | Derive view only when membership_required is absent; derive set when it is explicitly supplied | Clarify ambiguous natural-language intent | Every request |  |
| Desired profile value | membership_required is exactly Yes, No, Y or N | Block an explicit set | Ask whether membership should be required | Set request |  |
| Runtime context | Selected project and execution_options | Hold dispatch until normal FSCR context is ready | Follow the routed project workflow | Before preview or execution |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| membership_required is Yes, No, Y or N | Accept and pass exact intent to defaulting; reject other strings, numbers and booleans | Value is supplied |  |
| membership_required is blank, null or whitespace-padded | Reject; blank/null never mean No, omitted, or clear | Value is supplied |  |
| operation=set and membership_required is absent | Return missing required value, with no default mutation | Explicit set request |  |
| operation=view with a supplied desired value | Hold for clarification of contradictory intent | Explicit view request |  |
| Request shape | Accept only target, operation, membership_required, project/execution context and matching fixed identity/scope assertions; reject unknown writable fields | Every request |  |
| Multiple environments or conflicting desired values | Reject the single-record request; do not silently choose a row or batch | Every request |  |

## Result Classification

| Situation | What Happens |
|---|---|
| Validated operation is view | Select PJFTM.VIEW_READY; return the fresh current value and perform no write |
| Validated operation is set and normalized requested code equals current code | Select PJFTM.NOOP_READY; return a verified no-op without PATCH |
| Validated operation is set and normalized requested Y/N differs from current Y/N | Select PJFTM.PREVIEW_GATE; prepare only the bounded existing-Site update handoff |
| Required input or state cannot be classified | Select PJFTM.HANDLE_ERROR; do not invent a default or transition |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTM.VALIDATE_INPUT | step | 1 | validate_input | valid->PJFTM.READ_PROFILE;invalid->PJFTM.HANDLE_ERROR | none | stop | Every supplied request |
| PJFTM.CLASSIFY_REQUEST | decision | 10 | evaluate_result | view->PJFTM.VIEW_READY;noop->PJFTM.NOOP_READY;update->PJFTM.PREVIEW_GATE;failure->PJFTM.HANDLE_ERROR | PJFTM.ENFORCE_DESIGN | stop | Classify validated request and fresh Site state |
