# Benefit Provider Input Validation

Require a supported operation, selected environment and active Run Book for mutation, a metadata-valid organization name and effective date, metadata-valid supplied HDL keys for updates, and either complete location codes or complete task location names. Reject blank values, delimiters, unsupported attributes, invalid dates, and partial pairs. Always apply ClassificationName=Benefit Provider before metadata-required validation; replace omitted, blank, or conflicting names with this fixed value and disclose replacements. Do not ask for ClassificationCode. Any mandatory check result other than `valid` blocks preview. Name uniqueness is advisory under design enforcement; duplicates within user input are not hard input-validation failures.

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
| BEN_PROVIDER.VALIDATE_REQUEST | decision | 10 | validate_input | valid->BEN_PROVIDER.CHECK_DEPENDENCIES;invalid->BEN_PROVIDER.HANDLE_ISSUE | none | stop | Apply fixed ClassificationName=Benefit Provider to both applicable rows without requesting ClassificationCode before validating mandatory inputs, operation, environment, current Organization metadata, source shape, and supplied HDL keys using the existing assisted workflow; do not treat input name duplication as invalid |
| BEN_PROVIDER.RECHECK_DECISION | decision | 44 | validate_input | valid->BEN_PROVIDER.FINAL_WARNINGS;invalid->BEN_PROVIDER.HANDLE_ISSUE | BEN_PROVIDER.REVIEW_NAME | stop | Stage only exact displayed selected Apply values and corresponding association name references; revalidate changed values, current metadata, supplied HDL keys, and source integrity; Keep as configured and Skip preserve input; repeat uniqueness at FINAL_WARNINGS |
