# Schedule and Shift Options Input Validation

Source: user-provided authoring instruction, 19 October 2026: pass null when explicitly clearing or removing a field value. This changes field-value semantics only; existing operation scope and execution routes remain authoritative.

## Source Basis

- AC5 successful-load readback and comparison with the exact approved changes, user-provided authoring request.
- Schedule and Shift Options UI Skeleton, developer-provided
- Schedule and Shift Options Technical Design Document for FSCR, Confluence page 21805560036

## Default Candidate Validation

For update preparation, use the default selection contract in ora_defaulting_rules.md before evaluating required groups. An omitted in-scope setting with a documented default is evaluated using that candidate without asking the user to provide or confirm it; an explicit value is never treated as omitted. Apply all existing field validation to the chosen explicit value or candidate. Evaluate If Missing only after default candidate selection: an eligible omitted value is not a missing-input blocker. A setting without an eligible default still requires user input. Candidate validation does not finalize a default or persist a change. Successful-load verification uses only its approved baseline, never candidates.

Source clarification, 2 November 2026: user requests #NULL string encoding for explicit field removal or clearing across Workforce Scheduling Data Loader DAT tasks. Applies to all supported editable fields; existing task-specific restrictions remain binding.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Setup option identity | SetupParamId, ParameterCode, current ParameterValue | Stop | Load and select exactly one current setup-option row | Any update request | resolve_current_schedule_common_setups |
| Required scheduling values | NUMBER_SCHEDULE_PERIOD, RESPONSIBILITY_TYPE, SKILL_TYPE | Use an eligible documented default; stop only if no eligible value remains | Require NUMBER_SCHEDULE_PERIOD from the user because it has no default; resolve omitted RESPONSIBILITY_TYPE and SKILL_TYPE through the default selection contract without separate confirmation | The corresponding parameter is updated | resolve_setup_option_common_lookup |
| Content Type | CONTENT_TYPE | Use the documented default selection; stop if unresolved | Validate explicit selections or the default candidate from ora_defaulting_rules.md through the existing content-type lookup | CONTENT_TYPE is updated | resolve_content_type |
| Shift-change timing | At least one of the relevant hours or minutes values, or an eligible documented default candidate | Use the documented default for an omitted timing pair; stop only if no eligible value remains | Validate the explicit timing pair or the default candidate from ora_defaulting_rules.md; do not ask for numeric values or confirmation when the timing is omitted | Cover, Drop, On-call Swap, or Regular Swap timing is updated | |
| Self-scheduling alert | WHEN_TO_SEND_RULES_NOT_MET_ALERT | Use the documented default; stop only if no eligible value remains | Validate the explicit value or the default candidate from ora_defaulting_rules.md as a whole number from 1 through 96 | The alert timing is updated | |

## Verification Request Contract

The existing update request uses the original validation path. A successful-load verification request uses only the verification contract below; it must not re-enter defaults, proposal preparation, approval, or submission.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Successful-load evidence | Require the existing provider status result for the exact submitted load in the approved environment, confirming completed success with no failed objects or returned errors. Accepted initiation, in-progress, failed, unknown, or partial results do not qualify | A status/read check requests saved-change verification | |
| Approved comparison baseline | Require the exact approved submitted identities, normalized values, resolved business meanings, applied defaults, and retained approved Complete Summary for that load. Do not reconstruct the baseline from fresh values or a later request | A status/read check requests saved-change verification | |
| Branch selection | Return load_success only when both verification checks pass; otherwise return invalid and explain why verification cannot proceed. For an ordinary preapproval update return valid only after its existing input checks pass | Always | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| NUMBER_SCHEDULE_PERIOD | Accept a whole number from 1 through 20 | NUMBER_SCHEDULE_PERIOD is updated | |
| MAX_EDITABLE_PAST_SCHEDULE_PERIODS | Accept a whole number from 0 through 10 | MAX_EDITABLE_PAST_SCHEDULE_PERIODS is updated | |
| Alert timing | Accept a whole number from 1 through 96 | WHEN_TO_SEND_RULES_NOT_MET_ALERT is updated | |
| Hours | Accept a nonnegative whole number | A shift-change hours field is supplied | |
| Minutes | Accept a whole number from 0 through 59 | A shift-change minutes field is supplied | |
| Shift-change timing pair | Reject when both hours and minutes are null or non-positive | A shift-change timing parameter is updated | |
| Required lookup values | Reject a blank or unresolved Responsibility Type, Skill Type, Partial Shift Swap, or Flexible Duration Shift Swap value | The corresponding parameter is updated | resolve_setup_option_common_lookup |
| Worker Search Fields mandatory state | Allow an empty WORKER_SEARCH_FIELDS selection | WORKER_SEARCH_FIELDS is updated | |
| Worker Search Fields selection limit | Reject more than four selected values | WORKER_SEARCH_FIELDS is updated | |
| Explicit clear or remove-value intent | Normalize an explicit request to clear or remove an existing field value to an explicit null (semantic clear) for that named field. Retain the field in the requested change set. For the existing Data Loader DAT route, pass the exact string #NULL as that field's source value so the generated DAT contains #NULL, without quote characters around the marker. Do not pass a language-level null that becomes a blank cell; do not omit the field or replace the clear with empty text, a default, false, zero, or the text null. A blank cell alone is not clear intent. Preserve the distinction between an omitted field, an explicit clear, empty text, an empty selection, false, and zero. | An existing field value is explicitly cleared or removed | |
| Clear marker validation | Treat #NULL as the transport encoding of an explicitly requested clear, not as a date, number, Boolean, lookup value, or ordinary replacement text. Apply required-field, conditional-required, editability, and scope checks to the semantic null before encoding. Use the marker only for explicitly cleared fields; do not insert it into omitted fields, ordinary updates, or record-deletion actions. This DAT encoding does not establish an encoding for another provider or authorize another route. | A Data Loader update explicitly clears a supported field | |
| Required and read-only field clearing | Validate explicit null against the same field's existing required, conditional-required, type, and editability checks. Reject clearing a required or read-only field or an out-of-scope edit; this contract does not make a protected field optional or editable. | An explicit null is requested | |
| Omitted update field | Retain the current value when a field is omitted from the requested update; never infer null from omission, a missing readback attribute, or a blank source cell without explicit clear intent. | An existing record is updated | |
| Field clear versus record removal | Treat removal of a field value as null. Treat deletion of a parent, child row, or membership as a distinct operation subject to the task's existing delete and relationship rules; do not encode a record deletion as null. Preserve separately documented empty-selection behavior. | A request uses clear, remove, delete, or an empty selection | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SSO.VALIDATE | step | 1 | validate_input | valid->SSO.DEPENDENCIES;load_success->SSO.READBACK;invalid->SSO.FETCH_LOAD_DIAGNOSTICS | none | stop | Always |
