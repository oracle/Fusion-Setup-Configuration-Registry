# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Milestone identity | operation, code, optional lookup_type | MILESTONE_INVALID_INPUT | Request one exact code and create or update intent. Scope resolves to PJT_REQMT_MILESTONE when omitted. | Preview, preparation and verification | |
| Bulk create | operation=bulk_create, nonempty rows, optional lookup_type | MILESTONE_INVALID_INPUT | Supply the ordinary create fields for each row. A row may include dff for the bulk preview. Supply the operation at the request level. | Bulk create | |
| Native create values | meaning (Code Meaning), description, enabled, start_date, end_date, display_sequence and tag | FSM reports a missing required Code Meaning during native validation. | Capture Code Meaning during intake and use the field and value rules in [Defaulting Rules](ora_defaulting_rules.md). | Create and bulk create | |
| Native edit intent | meaning, description, enabled, start_date, end_date, display_sequence, tag or clear_description | MILESTONE_INVALID_INPUT when a native update carries no field intent | Obtain an explicit native field change and apply the optional-field rules in ora_defaulting_rules.md. | Updates that request native fields | |
| Lookup type preview | operation=update_lookup_type, optional lookup_type, meaning and description | MILESTONE_INVALID_INPUT when no type field is provided | Resolve the fixed delivered lookup type and its writable metadata. | Explicit type preview | resolve_milestone_extension |
| Deployed DFF | dff object of deployed labels or exact API names and values, optional exact context code or explicit JSON null on update | Block an empty, unresolved or unsupported DFF request. | Supply every effective field once. Use either Context Segment or __FLEX_Context. Apply omission and clear semantics from ora_defaulting_rules.md. | Code create, bulk create or update with DFF intent, including DFF-only updates | resolve_milestone_extension |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Scope and identity | Reject a conflicting or blank lookup type. Preserve the case and exact spelling of a supplied code. | Every request | |
| Field ownership | Identify the saved code, map supported value changes and carry forward omitted fields. | Create and update | |
| Native validation | Preserve the native diagnostics for required values, uniqueness, text limits, dates and other business checks. | Native review or execution evidence | |
| Deployed segment values | Validate against the destination schema and supply mandatory values. Fusion defaults apply to omitted optional fields introduced by the new context. Use JSON null for an allowed optional text clear. | DFF update or create with DFF intent | resolve_milestone_extension |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJT.MILESTONE.VALIDATE_REQUEST | decision | 20 | validate_input | valid->PJT.MILESTONE.APPLY_DEFAULTS;invalid->RETURN_ISSUES | PJT.MILESTONE.SELECT_OPERATION | stop | Validate scope, exact identities and allowed fields. Check all bulk rows and block repeated identities before writing an archive. |
