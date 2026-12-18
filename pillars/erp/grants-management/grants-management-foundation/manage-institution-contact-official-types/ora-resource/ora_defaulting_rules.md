# Institution Contact Official Types Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| LookupType | Fixed ORA_GMS_OFFICIAL_TYPE | Institution Contact Official Types lookup scope | No | |
| EnabledFlag | Y for a new code when omitted. Include it in the preview and POST | Absent code in a create or validate request | No. Preserve explicit N | read_official_type_codes |
| LookupCode and Meaning | Required exact values | Create or validate | No | |
| Description, StartDateActive, EndDateActive, DisplaySequence and Tag | Omit unsupplied fields from create. Report the observed saved values | New code | No | |
| Standard fields and parent text | Preserve omitted saved values | Update | No | |
| Required DFF and context | For a new code, use a concrete deployed default only if the planner validates it. Resolve a deployed context default against the enabled options and include any derived DFF values in the approval preview. Keep omitted existing DFF values | New code with a required field or an applicable context default | No; explicit values take precedence | |

An existing code matched by a create request has no new-code defaults. Fusion populates audit fields.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.DEFAULTS | step | 20 | apply_default | applied->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.ROUTE;issues->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.BLOCKED | GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.INPUT | stop | Select approved defaults for use only after absence is verified. Preserve supplied standard and DFF values |
