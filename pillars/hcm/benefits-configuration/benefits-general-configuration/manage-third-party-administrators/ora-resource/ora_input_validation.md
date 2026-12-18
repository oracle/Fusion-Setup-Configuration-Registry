# Manage Third-Party Administrators Input Validation

| Requirement | Applies when | Blocking result |
|---|---|---|
| Operation | Every request | Require sample, create, update, or inactivate. |
| Environment and task context | Validation or load | Require selected environment and matching active Run Book before mutation. |
| Organization name | Create | Require a nonblank, current-metadata-valid value. |
| Supplied HDL keys | Update or inactivate | Validate supplied HDL keys and effective-date intent against current loader metadata; no existing-record lookup or application row-existence evidence before preview or handoff. |
| Effective date | Date-effective operation | Validate supplied dates and operation-specific effective-date intent against current loader metadata; Fusion HDL resolves the target during load. |
| Location | Create or update when required | Require both explicit codes or both task location names; reject mixed or partial pairs. |

Reject blank or whitespace-only required values, unsupported attributes, DAT
delimiters or line breaks, values beyond current metadata lengths, invalid
dates, and update requests with no supported change. Always apply `ClassificationName=Third Party Administrator` before metadata-required validation;
replace omitted, blank, or conflicting names with this fixed value and disclose
replacements. Do not ask for `ClassificationCode`. Validate section names,
metadata order, row width, delimiters, and operation keys with `core.data-loader`.
Return `valid`, `missing`, `invalid`, `ambiguous`, or `unsupported`; any mandatory check result other than `valid` blocks preview.


Name uniqueness is advisory under [design enforcement](ora_design_enforcement.md). Duplicates within user input are not hard input-validation failures.

HTTP 403 from the location LOV is a non-error `unverified_forbidden`
warning under [reference resolution](ora_reference_lookups.md#reference-lov-http-403).
Preserve input and continue independent checks. Do not throw, append a validation
error, fail reference validation or a dependent gate solely for this 403, refresh
authentication, retry, switch endpoints, or claim verified. Missing required
derived source values remain a separate readiness gap before DAT preparation or
preview; never invent values. Loader metadata and supplied HDL key validation
remain mandatory.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_TPA.VALIDATE_REQUEST | decision | 10 | validate_input | valid->BEN_TPA.CHECK_DEPENDENCIES;invalid->BEN_TPA.HANDLE_ISSUE | none | stop | Apply fixed ClassificationName=Third Party Administrator to both applicable rows without requesting ClassificationCode before validating mandatory inputs, operation, environment, current Organization metadata, source shape, and supplied HDL keys using the existing assisted workflow; do not treat input name duplication as invalid |
| BEN_TPA.RECHECK_DECISION | decision | 44 | validate_input | valid->BEN_TPA.FINAL_WARNINGS;invalid->BEN_TPA.HANDLE_ISSUE | BEN_TPA.REVIEW_NAME | stop | Stage only exact displayed selected Apply values and corresponding association name references; revalidate changed values, current metadata, supplied HDL keys, and source integrity; Keep as configured and Skip preserve input; repeat uniqueness at FINAL_WARNINGS |
