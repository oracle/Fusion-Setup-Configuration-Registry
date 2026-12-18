# Time Device Export Data Input Validation

## Source Basis

- Time Profiles Technical Design Document for FSCR, Confluence page 21722044713, read 2026-09-23.
- Developer-provided Time Device Export Data field definitions and create-payload reference, 2026-09-23.
- Developer-provided business-only Complete Summary requirements, 2026-09-23.

- User directive, 26 October 2026: Start Date must be explicitly provided or confirmed, never defaulted to today; Number Of Days in Period and Number Of Objects in Batch must be positive whole numbers when supplied.

## Complete Summary Input Contract

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Verified summary source | Generate the summary only from populated structured business values that completed validation, applicable lookup resolution, and defaulting or preservation | A Complete Summary is prepared | |
| User selections | Include every verified user-provided business value | Every Complete Summary | |
| Applied defaults | Include every user-facing default that was actually applied in a separate Defaults Applied section | Every Complete Summary | |
| Blank and metadata values | Omit blank, null, unused, and metadata-only values | Every Complete Summary | |
| Populated children | Show populated child records using business labels only; do not render an empty child section | A child record has values | |
| Summary readiness | Always generate and display the Complete Summary and Defaults Applied immediately before requesting provider-owned approval | A create or update request is ready for provider approval | |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Export data identity | Name | Block the create or provider update request | Provide a non-empty Name | Create or provider update preparation | |
| Start Date authorization | An unambiguous Start Date explicitly provided or explicitly confirmed by the user | Block create or update preparation and request a date or explicit confirmation of the displayed date | Obtain an explicit user-provided date or confirmation for the exact date; never assume the current date | Create or provider update preparation | |
| Search criteria | At least one user-provided business attribute | Block the search request | Provide one or more business attributes to evaluate | Search or update selection | search_time_device_export_data_by_criteria |
| Summary readiness | Complete Summary and Defaults Applied | Block provider approval | Generate the required business-only summary from verified structured values | Create or update | |

## Creation Intake Disclosure

Before preparing a new Time Device Export Data definition, show every supported
configuration field below. Mark `Name` and an explicitly provided or confirmed `Start Date` as required. Do not present a
subset of optional fields as the complete creation input set.

| Configuration Field | Required | Input Type |
|---|---|---|
| Name | Yes | Text |
| Description | No | Text |
| Start Date | Yes | User-provided or explicitly confirmed date |
| Number Of Days in Period | No | Positive whole number |
| Number Of Objects in Batch | No | Positive whole number |
| First Name | No | Checkbox |
| Last Name | No | Checkbox |
| Badge ID | No | Checkbox |
| Payroll Time Types | No | Checkbox |
| Schedule | No | Checkbox |

## Operation-Specific Intake

Search and read-only reuse require at least one supported business criterion;
do not require a create Name, Start Date, period, batch size, or checkbox values
merely to find or reuse an existing definition. Create and Update retain their
existing Name, explicit Start Date, and supplied-field validation requirements.
A create-use-existing choice returns one verified existing record and ends the
create path; it does not inherit the create validation or approval steps.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Explicit field-clear intent | Interpret an explicit user request to remove or clear a field, or the exact #NULL marker, as clear intent for that field on the selected existing record; retain the exact uppercase #NULL marker in the task input handed to core.data-loader. Do not interpret a request to delete a record, remove a child row, or unselect a checkbox as a field-null request | A supported update or correction explicitly requests field clearing | |
| Omission is not clearing | An omitted field or blank input cell alone does not request clearing. Preserve the task's existing omission and unchanged-value rules; never generate #NULL from silence, zero, false, or an empty optional row | A field has no explicit clear intent | |
| Clear eligibility | Accept clear intent only for an editable, nullable field supported by the selected task operation and current provider metadata. Preserve required and conditional requirements, immutable fields, persisted keys, parent-child correlations and effective-date context. Block unsupported or unknown clearing before provider handoff; do not infer nullability from optional user intake | A field has explicit clear intent | |
| Clear validation precedence | Validate clear intent separately before applying value-only type, enum, date, numeric, Boolean or reference-selection checks. An eligible #NULL marker is not a literal business value or a lookup search term. Reject a required or non-nullable field clear rather than substituting a default or dropping the change | A field has explicit clear intent | |
| Clear input fidelity | Keep the target field present with the exact #NULL marker in prepared task input, including supported parent and child fields. A clear-only update is an explicit change; do not omit it under populated-field-only rules or replace it with a blank cell, the text null, a current value or a default. Provider-owned processing and approval remain authoritative | An eligible clear is prepared for core.data-loader | |
| Clear scope | A field-clear request does not authorize a new operation, collection replacement, child deletion, direct REST mutation, metadata lookup or alternate execution route. Keep all existing identity, capability, dependency, usage-review and provider approval gates | A field has explicit clear intent | |
| Requested-clear summary | Show each accepted explicit clear using its business field label and the business value Cleared in the existing change summary before provider-owned approval. This is an exception to omission of blank or null summary values; never display #NULL as a selected business value or applied default | An update or correction contains an eligible explicit clear | |
| Name is mandatory | Reject a missing or empty Name | Create or provider update preparation | |
| Description is optional | Accept Description when supplied; omit it when not supplied | Always | |
| Start Date requires user input or confirmation | Require an unambiguous date explicitly provided by the user or an explicit affirmative confirming the exact displayed date. If missing or unconfirmed, stop and request it. Never default to the current date or treat silence or a general create/update request as date confirmation. On update, retaining an existing date requires explicit user confirmation of that date. | Create or provider update preparation | |
| Start Date normalization | Normalize the explicitly provided or confirmed, unambiguous Start Date to YYYY-MM-DD and write that exact value to `TcdExpStartDate` in every generated Data Loader source before validation or submission | An explicitly provided or confirmed Start Date is available | |
| Ambiguous or unresolvable Start Date | Block provider handoff and request an unambiguous date | Start Date cannot be normalized safely | |
| Number Of Days in Period is optional | Accept only a finite positive whole number greater than zero when supplied; reject zero, negatives, fractional values, nonnumeric text, and Boolean values. Do not round, truncate, or coerce invalid input. Omit it when not supplied | Always | |
| Number Of Objects in Batch is optional | Accept only a finite positive whole number greater than zero when supplied; reject zero, negatives, fractional values, nonnumeric text, and Boolean values. Do not round, truncate, or coerce invalid input. Omit it when not supplied | Always | |
| First Name is optional | Accept First Name as an optional Boolean; prepare only `true`/`false` under the Boolean Value Contract | Always | |
| Last Name is optional | Accept Last Name as an optional Boolean; prepare only `true`/`false` under the Boolean Value Contract | Always | |
| Badge ID is optional | Accept Badge ID as an optional Boolean; prepare only `true`/`false` under the Boolean Value Contract | Always | |
| Payroll Time Types is optional | Accept Payroll Time Types as an optional Boolean; prepare only `true`/`false` under the Boolean Value Contract | Always | |
| Schedule is optional | Accept Schedule as an optional Boolean; prepare only `true`/`false` under the Boolean Value Contract | Always | |

## Boolean Value Contract

Use `true` or `false` for First Name, Last Name, Badge ID, Payroll Time Types,
and Schedule. The corresponding fields are `FirstNameFlag`, `LastNameFlag`,
`PersonBadgeIdFlag`, `PayTimeTypesFlag`, and `ScheduleFlag`.

- An explicit include/selected choice means `true`; an explicit exclude/not-selected
  choice means `false`. Do not infer a selection from a nonempty string.
- Use native Boolean `true`/`false` in structured JSON/provider data. In the
  plain-text XLSX, CSV, or DAT representation, use the lowercase text `true` or
  `false`; keep the shared Data Loader's text-cell workbook convention.
- Prepared flag values must not use `Y`/`N`, `Yes`/`No`, `1`/`0`, `True`/`False`,
  or `Selected`/`Not selected`. Block preparation or validation until those
  representations are corrected from verified user intent.
- Omitted optional flags remain omitted or blank. Omission is not `false`.
- Show Boolean values as lowercase `true`/`false` in search results, the Complete
  Summary, Defaults Applied when relevant, and update impact comparisons.
- A captured load containing an old representation must be cancelled and
  validated again with corrected source values; never change an approved or
  pending in-memory load in place.

This contract concerns the five business flags above. Catalog availability and
export/import capability metadata retain their catalog-defined representation.

## Provider Field Mapping

| Business Field | Provider Field | Value Handling |
|---|---|---|
| Name | Name | Required business value |
| Description | Description | Optional business value |
| Start Date | TcdExpStartDate | Explicitly user-provided or user-confirmed business date; write the validated YYYY-MM-DD value to generated Data Loader sources |
| Number Of Days in Period | TcdExpDuration | Optional validated positive whole number |
| Number Of Objects in Batch | TcdExportBatchSize | Optional validated positive whole number |
| First Name | FirstNameFlag | Optional Boolean `true`/`false`; omit when not supplied |
| Last Name | LastNameFlag | Optional Boolean `true`/`false`; omit when not supplied |
| Badge ID | PersonBadgeIdFlag | Optional Boolean `true`/`false`; omit when not supplied |
| Payroll Time Types | PayTimeTypesFlag | Optional Boolean `true`/`false`; omit when not supplied |
| Schedule | ScheduleFlag | Optional Boolean `true`/`false`; omit when not supplied |

## Preservation Rules

| Rule | What Happens | Applies When |
|---|---|---|
| Supplied business values | Preserve every supplied field value through validation for the provider-owned create or update flow | A field is supplied |
| Omitted optional fields | Keep an omitted optional field absent from the provider request; do not substitute a value or send an explicit `false` value | A field is not supplied |
| Start Date representation | Preserve the explicitly user-provided or user-confirmed Start Date for business interaction and use its validated normalized YYYY-MM-DD representation in the provider request and every generated Data Loader source | Start Date is explicitly provided or confirmed |
| Unspecified format and range rules | Enforce the documented Start Date normalization and positive-whole-number requirements; do not invent additional numeric bounds or checkbox dependencies | A supplied optional field is evaluated |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A search or update is requested | Require at least one user-provided business attribute and evaluate every supplied attribute as a conjunctive criterion | Retrieve every page, show all matching candidates, and request a selection when multiple candidates match | search_time_device_export_data_by_criteria |
| A new Time Device Export Data definition is prepared | Check exact Name, then case-insensitive partial Name, then every supplied non-Name attribute when neither Name check finds a match | If a match is found, present it and wait for the user's use-existing or create-new choice | search_time_device_export_data_by_criteria |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TDEDEXPORT_VALIDATE_INPUT | step | 10 | validate_input | valid->TDEDEXPORT_SEARCH_EXPORT_DATA;invalid->TDEDEXPORT_INPUT_BLOCKED | TDEDEXPORT_FEATURE_AVAILABILITY | stop | Search, read-only reuse, Create, or Update; Search and reuse require supported criteria only; Create and Update require an explicitly provided or confirmed Start Date and validate supplied period and batch values as positive whole numbers; supplied business flags must satisfy the true/false Boolean Value Contract |
