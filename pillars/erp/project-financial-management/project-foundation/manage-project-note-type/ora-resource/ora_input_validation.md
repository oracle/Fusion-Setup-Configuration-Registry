# Project Note Type input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task identity | Project Financial Management PJF_PROJ_MNG, Project Foundation ORA_PJF_PROJECT_FOUNDATION_FA, PJF_MANAGE_PROJECT_NOTE_TYPE, selected target environment | BLOCKED | Resolve the exact Projects catalog assignment and target | Always | |
| Operation and scope | Review, create or update. An omitted LookupType uses the fixed ZMM_NOTE_TYPE. Explicit null, blank or another type is invalid | VALIDATION_FAILED | Specify the operation and exact lookup when supplied | Always | |
| Targeted code | Exact LookupCode of 1–30 characters. Preserve the code as supplied. One operation per code in a batch | VALIDATION_FAILED | Supply each exact code once. A whole-lookup review omits the codes | Create, update or targeted review | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Meaning | Require nonblank text of 1–80 characters on create. Validate shape when supplied. | Create or supplied Meaning | |
| Child Description | Allow up to 240 characters. Supplied text sets the child Description. An explicit empty string clears it on update. Reject null. | Supplied Description | |
| Enabled | Accept exactly Y or N when supplied. | Supplied EnabledFlag | |
| Effective dates | Accept valid YYYY-MM-DD dates. On create, omission, an empty string or null leaves the native date cell blank. On update, omission preserves the saved date, an empty string clears it and null is invalid. If both resulting endpoints exist, End Date must be on or after Start Date. Equal dates are valid. | StartDateActive or EndDateActive | |
| Display Sequence | Accept a whole number and preserve zero. On create, blank or null leaves the new cell blank. On update, a supplied value must be a whole number. Omitting it preserves the saved value. FSM Import checks native precision. | Supplied DisplaySequence | |
| Tag | Accept nonblank text and preserve it as entered in the native child Tag column. Omit it for a blank default on create or to preserve the saved Tag on update. | Supplied or omitted Tag | |
| Lookup DFF | Reject the Lookup_DFF request field with UNSUPPORTED. Use the existing native child CSV header. | Supplied Lookup_DFF | |
| Expected values | On update, accept assertions for saved business fields. Explicit blank or null asserts a saved blank. Omission derives the baseline from the current export. | Update | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJF.PNT.INPUT | decision | 10 | validate_input | valid->PJF.PNT.BASELINE;invalid->PJF.PNT.RETURN_ISSUES | none | stop | Validate task target, request and all submitted fields without normalizing away field presence. For Task Hook, validate original operation and approved changes against the immutable final artifact |
