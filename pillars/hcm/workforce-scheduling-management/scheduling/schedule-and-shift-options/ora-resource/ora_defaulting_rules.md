# Schedule and Shift Options Defaulting Rules

## Source Basis

- WFM-82709 recommended defaults and user-provided authoring instruction: explicit user values always take precedence over defaults.
- User-provided workflow correction: use documented defaults when no explicit value is supplied, without asking the user to provide or confirm those defaults.

## Default Selection Contract

Use defaults only for unspecified settings within the requested configuration scope. Do not expand a targeted update to unrelated settings. Explicit user values always take precedence, including zero, Disabled, false, an empty selection, and an explicit blank or null. Validate explicit values as supplied; invalid or unavailable values remain blockers and must never trigger a fallback default. An explicit multi-selection replaces the default selection as a whole; do not merge or add default entries. An explicit hours/minutes timing pair takes precedence as a whole; never fill its other component with a default lead time.

When an in-scope setting has no explicit user value, select its documented default automatically for proposal preparation. Do not ask the user to supply the omitted value, confirm the default, or approve default selection separately. Wording such as "approved lead times" without numeric values does not supply an explicit timing value: select the documented Cover, Drop, On-Call Shift Swap, and Regular Shift Swap defaults. Ask for input only when no documented default exists, an explicit value fails validation, or a required lookup cannot resolve the selected value. Keep any other validation or dependency blocker separate; do not turn an eligible omitted value into a missing-input blocker.

Before input validation, identify eligible default candidates from the table below without persisting or finalizing them. Validate these candidates through the same existing range, identity, and lookup checks as explicit inputs. Resolve business meanings through the existing REST providers before SSO.DEFAULTS applies any default; no lookup code or identifier may be invented. Stop if a candidate is unavailable or ambiguous. Record only defaults actually applied in Defaults Applied and show current versus proposed values in the existing complete proposal. Applying a default prepares a proposal and never authorizes persistence. Do not apply defaults during successful-load verification.

Use the existing provider-owned approval process for the complete proposal after all gates pass. Default selection does not require an additional confirmation and does not replace approval of the proposed configuration change.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ParameterValueArray | Convert an existing comma-delimited server value to a UI Set; join selected values with commas on update | CONTENT_TYPE or WORKER_SEARCH_FIELDS is displayed or updated | No | |
| ParameterValueNumber | Convert the existing server value to a number; copy the supplied normalized number to ParameterValue on update | NUMBER_SCHEDULE_PERIOD, MAX_EDITABLE_PAST_SCHEDULE_PERIODS, or WHEN_TO_SEND_RULES_NOT_MET_ALERT is updated | No | |
| Shift-change timing | Derive hours as floor(ParameterValue divided by 60) and minutes as the remainder; recombine to total minutes on update | A shift-change timing parameter is displayed or updated | No | |
| RESPONSIBILITY_TYPE | Existing Schedule Manager responsibility value | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No | resolve_setup_option_common_lookup |
| SKILL_TYPE | Job | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No | resolve_setup_option_common_lookup |
| CONTENT_TYPE | Competencies, Languages, and Licenses and Certifications | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No | resolve_content_type |
| WORKER_SEARCH_FIELDS | Job Family Name, Business Unit Name, Business Title, and Work Pattern Match | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No | resolve_setup_option_common_lookup |
| MAX_EDITABLE_PAST_SCHEDULE_PERIODS | 2 | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No |  |
| WHEN_TO_SEND_RULES_NOT_MET_ALERT | 96 hours before the self-scheduling window closes | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No |  |
| Cover Shift minimum lead time | 72 hours before shift start | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No |  |
| Drop Shift minimum lead time | 72 hours before shift start | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No |  |
| On-Call Shift Swap minimum lead time | 72 hours before shift start | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No |  |
| Regular Shift Swap minimum lead time | 24 hours before shift start | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No |  |
| FLEX_DURATION_SWAP | Enabled | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No | resolve_setup_option_common_lookup |
| PARTIAL_SHIFT_SWAP | Enabled | Setting is in scope, no explicit user value was supplied, and all applicable validation and lookup checks passed | No | resolve_setup_option_common_lookup |
| Any explicitly cleared field | No default; retain the explicit null defined in ora_input_validation.md | An update explicitly clears a field value; run existing validation rather than filling it from a current value or a create default | No | |

No numeric default is defined for NUMBER_SCHEDULE_PERIOD; require a user value when that setting is in scope. The conversion rows preserve the selected business value and do not authorize overriding explicit input. Use the documented timing conversion to recombine to total minutes on update.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SSO.DEFAULTS | step | 6 | apply_default | applied->SSO.DESIGN;not_applicable->SSO.DESIGN;blocked->SSO.FETCH_LOAD_DIAGNOSTICS | SSO.LOOKUP.COMMON | stop | An update contains a validated eligible default candidate or a UI-normalized value; never successful-load verification |
