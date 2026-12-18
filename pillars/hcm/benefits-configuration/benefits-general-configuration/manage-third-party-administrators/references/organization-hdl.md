# Third-Party Administrator Organization HDL

## Scope and business object

`BEN_MANAGE_THIRD_PARTY_ADMINISTRATOR` (Manage Third-Party Administrators)
uses the `Organization` HDL business object. The root file is
`Organization.dat`; retain that exact filename and the live template's metadata
order. This task creates and maintains third-party-administrator master
organizations; do not substitute another HDL object.

Use only the `Organization` root and the operation-required
`OrgUnitClassification` association. Exclude `OrgInformation` and every
Organization Information EFF section from every generated DAT file, even when
present in a live template or source workbook.

## Classification defaults

Always apply `ClassificationName=Third Party Administrator` to the `Organization` and
`OrgUnitClassification` rows before required-field validation and source
preparation. This task default is fixed: fill an omitted name and replace a
blank or conflicting supplied name with `Third Party Administrator`, disclosing any replacement.
Do not ask for `ClassificationCode`, derive a code, or perform a classification
reference lookup. Use the name alone; omit `ClassificationCode` from generated
DAT metadata, or leave its column blank when the current template retains it.
Validate the name-based source through `core.data-loader`. If live metadata
does not support that source, report a catalog/metadata gap without requesting
a classification code, inventing a value, or bypassing Core.

## Location derivation and defaults

For each create or update row, collect either the complete explicit
`LocationCode`/`LocationSetCode` pair, or Task Location Name plus Location Set
Name. If both codes are supplied, use them unchanged and skip `locationsLov`.
Otherwise require both names and issue a read-only
`GET /hcmRestApi/resources/latest/locationsLov` effective on the organization's
`EffectiveStartDate`, with `REST-Framework-Version: 9`. Match `LocationName`
and `SetName` exactly—no trim, case-fold, partial, or closest-match selection.
Require exactly one response and map its `LocationCode` to DAT `LocationCode`
and `SetCode` to DAT `LocationSetCode`.

Reject partial code pairs, partial name pairs, no location pair, and zero or
multiple exact name results. Never combine explicit and derived values.

For `OrgUnitClassification.Status`, retain a supplied metadata-valid value; if
omitted, default it to `A`. Do not apply `Status` to the `Organization` row
unless the live operation-specific template requires it. Use `YYYY/MM/DD` date
format.

## Reference lookup access denial

HTTP 403 from `locationsLov` is a non-error `unverified_forbidden` warning
under [reference resolution](../ora-resource/ora_reference_lookups.md#reference-lov-http-403).
Preserve input and continue independent checks without a validation error,
token refresh, retry, fallback endpoint, or a dependent gate failure solely for
this response. Do not use partial results or guess location codes. Missing
required location codes remain a separate source-readiness gap before DAT
preparation or preview. Restore authorized access to resume location resolution,
or revalidate a newly supplied complete explicit location code pair. Metadata
and supplied HDL key validation remain mandatory.

## Preflight and DAT validation

- Validate supported operation; selected environment and matching active Run
  Book; nonblank metadata-valid organization name; valid effective date; and
  metadata-valid supplied HDL keys for update or inactivation.
- Reject whitespace-only values, unsupported attributes, DAT delimiters or line
  breaks in scalar values, over-length values, invalid dates, and an update
  without a supported change.
- Use `core.data-loader` to validate current `Organization` metadata, section
  names, metadata order, delimiters, row width, required operation keys, and
  allowed status values. Stop for incompatible or ambiguous metadata.
- Require an `Organization` MERGE row and an operation-required
  `OrgUnitClassification` association. Reject `OrgInformation` `METADATA` or
  `MERGE` sections. Apply the fixed classification name to both applicable rows.
- Before preview, validate `ClassificationName=Third Party Administrator` in both applicable
  rows through current loader metadata. Do not populate or request
  `ClassificationCode`.

## Submission and recovery

Before Core Data Loader handoff or preview, follow the
[Name recommendation contract](../ora-resource/ora_design_enforcement.md).
For Create or an edit explicitly changing Name, validate uniqueness only within
user input. Record the displayed recommendation and Apply, Keep as configured,
or Skip. Apply changes only exact displayed selected values and revalidates
them, including corresponding association name references. Keep as configured
and Skip retain submitted values. Permit explicit acceptance of any remaining
warning; show a fresh warning only when final evidence has not already been
acknowledged. Duplicate input names do not block load after that explicit
decision. Never invent naming patterns or business values. Supplied HDL keys and mandatory metadata validation remain required.

Use `core.data-loader` for source conversion, validation, immutable archive
preparation, approval binding, upload, and status retrieval. Present approval
only after all preflight checks pass; a changed source, environment, operation,
or archive requires fresh validation and approval. Do not use direct REST
writes.

Classify failures as `input_validation`, `catalog_or_metadata_mismatch`,
`auth_authz`, `transport_environment`, `fusion_api`, `artifact_persistence`,
`approval_blocker`, `process_failed`, or `process_timeout`. For a failure,
persist redacted diagnostics with environment, operation, stage, artifact
reference, and safe next action. Do not automatically retry a mutation, roll
back a load, or expose secrets, tokens, full source rows, or protected IDs.
