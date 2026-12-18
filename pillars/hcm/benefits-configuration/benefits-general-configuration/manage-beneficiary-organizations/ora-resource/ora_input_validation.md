# Manage Beneficiary Organizations Input Validation

## Required inputs

| Requirement | Applies when | Required action if missing or invalid |
|---|---|---|
| Operation | Every request | Require a supported operation: sample, create, update, or inactivate. |
| Target environment and task context | Every request that validates or loads | Require a selected environment and active matching Run Book before a mutation. |
| Organization name | Create | Require a nonblank name accepted by current `Organization` metadata. |
| Supplied HDL keys | Update or inactivate | Validate supplied HDL keys and effective-date intent against current loader metadata; no existing-record lookup or application row-existence evidence before preview or handoff. |
| Effective-date intent | Create, update, or inactivate when metadata requires it | Validate supplied dates and operation-specific effective-date intent against current loader metadata; Fusion HDL resolves the target during load. |
| Changed values | Update or inactivate | Require at least one supported requested change. |
| Classification association | Create and update when metadata requires it | Require an `OrgUnitClassification` row with the fixed ClassificationName=Beneficiary Organization; do not request ClassificationCode. |
| Location input | Create or update when location is supplied or required | Require both `LocationCode` and `LocationSetCode`, or both Task Location Name and Location Set Name; reject a mixed or partial pair. |

## Field checks

- Reject blank or whitespace-only required values, invalid dates, unsupported
  attributes, DAT delimiters or line breaks in scalar values, and values that
  exceed the current metadata length.
- Validate every row, exact section name, metadata order, delimiter count, and
  operation-specific key using `core.data-loader`.
- Reject `OrgInformation` sections in a source or generated DAT archive.
- Always apply `ClassificationName=Beneficiary Organization` in both applicable rows before
  metadata-required validation. Do not ask for `ClassificationCode`. Replace
  omitted, blank, or conflicting names with this fixed value and disclose replacements.
- Preserve a supplied `OrgUnitClassification.Status` only when current metadata
  accepts it; otherwise stop rather than coercing it.
- An explicit complete `LocationCode`/`LocationSetCode` pair bypasses the
  location LOV and is mapped unchanged. For names, require one exact,
  effective-dated `locationsLov` result before source construction.
- A location LOV 403 records non-error `unverified_forbidden`; preserve input
  and continue independent checks under reference resolution. It is not an
  invalid field value or a failed mandatory check solely because access was
  denied. Missing required derived source values remain a separate readiness gap.
- Return `valid`, `missing`, `invalid`, `ambiguous`, or `unsupported`, with a
  field-level recommended action. Any mandatory check result other than `valid`
  blocks preview. Name uniqueness is a separate advisory rule owned by
  [design enforcement](ora_design_enforcement.md); a duplicate within user input
  is not a hard input-validation failure.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_ORG.VALIDATE_REQUEST | decision | 10 | validate_input | valid->BEN_ORG.CHECK_DEPENDENCIES;invalid->BEN_ORG.HANDLE_ISSUE | none | stop | Apply fixed ClassificationName=Beneficiary Organization to both applicable rows without requesting ClassificationCode before validating mandatory inputs, operation, environment, current Organization metadata, source shape, and supplied HDL keys using the existing assisted workflow; do not treat input name duplication as invalid |
| BEN_ORG.RECHECK_DECISION | decision | 44 | validate_input | valid->BEN_ORG.FINAL_WARNINGS;invalid->BEN_ORG.HANDLE_ISSUE | BEN_ORG.REVIEW_NAME | stop | Stage only exact displayed selected Apply values and corresponding association name references; revalidate changed values, current metadata, supplied HDL keys, and source integrity; Keep as configured and Skip preserve input; repeat uniqueness at FINAL_WARNINGS |
